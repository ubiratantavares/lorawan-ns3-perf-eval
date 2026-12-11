/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * PHY/MAC/Energy metrics collector and CT-003 CSV exporter implementation (RF-004, RNF-004).
 */

#include "metrics-tracker.h"

#include "ns3/end-device-lora-phy.h"
#include "ns3/end-device-lorawan-mac.h"
#include "ns3/logical-lora-channel-helper.h"
#include "ns3/lora-net-device.h"
#include "ns3/lora-tag.h"
#include "ns3/mobility-model.h"
#include "ns3/simulator.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <iomanip>
#include <limits>
#include <stdexcept>

namespace ns3
{
namespace lorawan
{

namespace
{

uint8_t
ReadNodeSpreadingFactor(Ptr<Node> node)
{
    auto netDev = DynamicCast<LoraNetDevice>(node->GetDevice(0));
    auto mac = DynamicCast<EndDeviceLorawanMac>(netDev->GetMac());
    return mac->GetSfFromDataRate(mac->GetDataRate());
}

double
ReadNodeTxPowerDbm(Ptr<Node> node)
{
    auto netDev = DynamicCast<LoraNetDevice>(node->GetDevice(0));
    auto mac = DynamicCast<EndDeviceLorawanMac>(netDev->GetMac());
    return mac->GetTransmissionPowerDbm();
}

uint32_t
ReadFirstConfiguredChannelHz(Ptr<Node> node)
{
    auto netDev = DynamicCast<LoraNetDevice>(node->GetDevice(0));
    auto channels = netDev->GetMac()->GetLogicalLoraChannelHelper()->GetRawChannelArray();
    for (const auto& ch : channels)
    {
        if (ch && ch->IsEnabledForUplink())
        {
            return ch->GetFrequency();
        }
    }
    return 868100000U;
}

uint32_t
ReadActivePhyFrequencyHz(Ptr<Node> node)
{
    auto netDev = DynamicCast<LoraNetDevice>(node->GetDevice(0));
    auto phy = DynamicCast<EndDeviceLoraPhy>(netDev->GetPhy());
    auto channels = netDev->GetMac()->GetLogicalLoraChannelHelper()->GetRawChannelArray();
    for (const auto& ch : channels)
    {
        if (ch && phy->IsOnFrequency(ch->GetFrequency()))
        {
            return ch->GetFrequency();
        }
    }
    return ReadFirstConfiguredChannelHz(node);
}

double
ConvertRssiToSnrDb(double rssiDbm)
{
    constexpr double kThermalNoise1HzDbm = -174.0;
    constexpr double kBandwidthHz = 125000.0;
    constexpr double kNoiseFigureDb = 6.0;
    return rssiDbm - kThermalNoise1HzDbm - 10.0 * std::log10(kBandwidthHz) - kNoiseFigureDb;
}

std::string
MapOutcomeToStatus(PhyPacketOutcome outcome)
{
    switch (outcome)
    {
    case RECEIVED:
        return "SUCCESS";
    case INTERFERED:
        return "COLLISION";
    case UNDER_SENSITIVITY:
        return "UNDER_SENSITIVITY";
    case NO_MORE_RECEIVERS:
        return "NO_MORE_RECEIVERS";
    case LOST_BECAUSE_TX:
        return "GW_TX_BUSY";
    default:
        return "COLLISION";
    }
}

} // namespace

void
MetricsTracker::AttachNodes(NodeContainer endDevices,
                            NodeContainer gateways,
                            Ptr<LoraChannel> channel,
                            energy::EnergySourceContainer energySources)
{
    m_channel = channel;
    InitGatewayRecords(gateways);
    InitNodeRecords(endDevices, energySources);
    ConnectEndDevicePhyTraces();
    ConnectGatewayPhyTraces();
}

void
MetricsTracker::InitGatewayRecords(NodeContainer gateways)
{
    m_gateways.clear();
    m_ns3ToLogicalGw.clear();
    for (uint32_t idx = 0; idx < gateways.GetN(); ++idx)
    {
        Ptr<Node> gw = gateways.Get(idx);
        m_gateways.push_back(GatewayRecord{idx, gw});
        m_ns3ToLogicalGw[gw->GetId()] = idx;
    }
}

void
MetricsTracker::InitNodeRecords(NodeContainer endDevices,
                                energy::EnergySourceContainer energySources)
{
    m_nodes.clear();
    m_ns3ToLogicalNode.clear();
    for (uint32_t idx = 0; idx < endDevices.GetN(); ++idx)
    {
        Ptr<Node> ed = endDevices.Get(idx);
        Ptr<energy::EnergySource> src =
            (idx < energySources.GetN()) ? energySources.Get(idx) : nullptr;
        NodeRecord rec;
        rec.logicalId = idx;
        rec.node = ed;
        rec.energySource = src;
        rec.nearestGwDistanceM = ComputeNearestGatewayDistance(ed);
        m_nodes.push_back(rec);
        m_ns3ToLogicalNode[ed->GetId()] = idx;
    }
}

void
MetricsTracker::ConnectEndDevicePhyTraces()
{
    for (const auto& rec : m_nodes)
    {
        auto netDev = DynamicCast<LoraNetDevice>(rec.node->GetDevice(0));
        netDev->GetPhy()->TraceConnectWithoutContext(
            "StartSending",
            MakeCallback(&MetricsTracker::OnPhyStartSending, this));
    }
}

void
MetricsTracker::ConnectGatewayPhyTraces()
{
    for (const auto& gw : m_gateways)
    {
        auto netDev = DynamicCast<LoraNetDevice>(gw.node->GetDevice(0));
        ConnectSingleGatewayPhy(netDev->GetPhy());
    }
}

void
MetricsTracker::ConnectSingleGatewayPhy(Ptr<LoraPhy> gwPhy)
{
    gwPhy->TraceConnectWithoutContext("ReceivedPacket",
                                      MakeCallback(&MetricsTracker::OnGwReceived, this));
    gwPhy->TraceConnectWithoutContext("LostPacketBecauseInterference",
                                      MakeCallback(&MetricsTracker::OnGwInterfered, this));
    gwPhy->TraceConnectWithoutContext("LostPacketBecauseUnderSensitivity",
                                      MakeCallback(&MetricsTracker::OnGwUnderSensitivity, this));
    gwPhy->TraceConnectWithoutContext("LostPacketBecauseNoMoreReceivers",
                                      MakeCallback(&MetricsTracker::OnGwNoMoreReceivers, this));
    gwPhy->TraceConnectWithoutContext("NoReceptionBecauseTransmitting",
                                      MakeCallback(&MetricsTracker::OnGwLostBecauseTx, this));
}

void
MetricsTracker::CaptureInitialSpreadingFactors()
{
    for (auto& rec : m_nodes)
    {
        rec.sfInitial = ReadNodeSpreadingFactor(rec.node);
        rec.sfFinal = rec.sfInitial;
    }
}

void
MetricsTracker::ScheduleSteadyStateSnapshots(double warmupSeconds, double durationSeconds)
{
    Simulator::Schedule(Seconds(warmupSeconds), &MetricsTracker::CaptureWarmupEnergy, this);
    Simulator::Schedule(Seconds(durationSeconds), &MetricsTracker::CaptureEndSnapshots, this);
}

void
MetricsTracker::CaptureWarmupEnergy()
{
    for (auto& rec : m_nodes)
    {
        if (rec.energySource)
        {
            rec.energyWarmupJ = rec.energySource->GetRemainingEnergy();
        }
    }
}

void
MetricsTracker::CaptureEndSnapshots()
{
    for (auto& rec : m_nodes)
    {
        rec.sfFinal = ReadNodeSpreadingFactor(rec.node);
        rec.sfFinalCaptured = true;
        if (rec.energySource)
        {
            rec.energyEndJ = rec.energySource->GetRemainingEnergy();
            rec.energyEndCaptured = true;
        }
    }
}

void
MetricsTracker::OnMacDutyCycleBlocked(uint32_t ns3NodeId, Ptr<const Packet> packet)
{
    auto nodeIt = m_ns3ToLogicalNode.find(ns3NodeId);
    const uint64_t uid = packet->GetUid();
    if (nodeIt == m_ns3ToLogicalNode.end() || m_packets.find(uid) != m_packets.end())
    {
        return;
    }
    Ptr<Node> node = m_nodes.at(nodeIt->second).node;
    TrackedPacket entry{uid,
                        Simulator::Now().GetSeconds(),
                        nodeIt->second,
                        ReadFirstConfiguredChannelHz(node),
                        ReadNodeSpreadingFactor(node),
                        ReadNodeTxPowerDbm(node),
                        false,
                        true,
                        {}};
    m_packets.emplace(uid, entry);
}

void
MetricsTracker::OnPhyStartSending(Ptr<const Packet> packet, uint32_t ns3NodeId)
{
    auto nodeIt = m_ns3ToLogicalNode.find(ns3NodeId);
    if (nodeIt == m_ns3ToLogicalNode.end())
    {
        return;
    }
    Ptr<Node> node = m_nodes.at(nodeIt->second).node;
    auto& entry = m_packets[packet->GetUid()];
    if (entry.packetUid == 0 && !entry.blockedByDutyCycle)
    {
        entry.packetUid = packet->GetUid();
        entry.timestampS = Simulator::Now().GetSeconds();
    }
    LoraTag tag;
    entry.nodeLogicalId = nodeIt->second;
    entry.channelHz = ReadActivePhyFrequencyHz(node);
    entry.spreadingFactor =
        packet->PeekPacketTag(tag) ? tag.GetSpreadingFactor() : ReadNodeSpreadingFactor(node);
    entry.txPowerDbm = ReadNodeTxPowerDbm(node);
    entry.transmittedOnPhy = true;
}

void
MetricsTracker::OnGwReceived(Ptr<const Packet> packet, uint32_t ns3GwId)
{
    RecordGatewayOutcome(RECEIVED, packet, ns3GwId);
}

void
MetricsTracker::OnGwInterfered(Ptr<const Packet> packet, uint32_t ns3GwId)
{
    RecordGatewayOutcome(INTERFERED, packet, ns3GwId);
}

void
MetricsTracker::OnGwUnderSensitivity(Ptr<const Packet> packet, uint32_t ns3GwId)
{
    RecordGatewayOutcome(UNDER_SENSITIVITY, packet, ns3GwId);
}

void
MetricsTracker::OnGwNoMoreReceivers(Ptr<const Packet> packet, uint32_t ns3GwId)
{
    RecordGatewayOutcome(NO_MORE_RECEIVERS, packet, ns3GwId);
}

void
MetricsTracker::OnGwLostBecauseTx(Ptr<const Packet> packet, uint32_t ns3GwId)
{
    RecordGatewayOutcome(LOST_BECAUSE_TX, packet, ns3GwId);
}

void
MetricsTracker::RecordGatewayOutcome(PhyPacketOutcome outcome,
                                     Ptr<const Packet> packet,
                                     uint32_t ns3GwId)
{
    auto pktIt = m_packets.find(packet->GetUid());
    auto gwIt = m_ns3ToLogicalGw.find(ns3GwId);
    if (pktIt == m_packets.end() || gwIt == m_ns3ToLogicalGw.end())
    {
        return;
    }
    pktIt->second.gwOutcomes[gwIt->second] = outcome;
}

double
MetricsTracker::ComputeDistanceToGateway(uint32_t nodeLogicalId, uint32_t gwLogicalId) const
{
    auto edMob = m_nodes.at(nodeLogicalId).node->GetObject<MobilityModel>();
    auto gwMob = m_gateways.at(gwLogicalId).node->GetObject<MobilityModel>();
    return edMob->GetDistanceFrom(gwMob);
}

double
MetricsTracker::ComputeNearestGatewayDistance(Ptr<Node> edNode) const
{
    auto edMob = edNode->GetObject<MobilityModel>();
    double minDistance = std::numeric_limits<double>::max();
    for (const auto& gw : m_gateways)
    {
        auto gwMob = gw.node->GetObject<MobilityModel>();
        minDistance = std::min(minDistance, edMob->GetDistanceFrom(gwMob));
    }
    return (minDistance == std::numeric_limits<double>::max()) ? 0.0 : minDistance;
}

double
MetricsTracker::ComputeRssiDbm(const TrackedPacket& pkt, uint32_t gwLogicalId) const
{
    auto edMob = m_nodes.at(pkt.nodeLogicalId).node->GetObject<MobilityModel>();
    auto gwMob = m_gateways.at(gwLogicalId).node->GetObject<MobilityModel>();
    return m_channel->GetRxPower(pkt.txPowerDbm, edMob, gwMob);
}

std::vector<const MetricsTracker::TrackedPacket*>
MetricsTracker::GetSortedPackets() const
{
    std::vector<const TrackedPacket*> ordered;
    ordered.reserve(m_packets.size());
    for (const auto& kv : m_packets)
    {
        ordered.push_back(&kv.second);
    }
    std::sort(ordered.begin(), ordered.end(), [](const TrackedPacket* a, const TrackedPacket* b) {
        if (a->timestampS != b->timestampS)
        {
            return a->timestampS < b->timestampS;
        }
        return a->packetUid < b->packetUid;
    });
    return ordered;
}

void
MetricsTracker::WriteCsvFiles(const std::string& outputDir) const
{
    std::filesystem::create_directories(outputDir);
    const std::filesystem::path base(outputDir);
    WritePacketsCsv((base / "packets.csv").string());
    WriteNodesCsv((base / "nodes.csv").string());
}

void
MetricsTracker::WritePacketsCsv(const std::string& filePath) const
{
    std::ofstream out(filePath, std::ios::out | std::ios::trunc);
    if (!out.is_open())
    {
        throw std::runtime_error("Failed to open packets.csv for writing: " + filePath);
    }
    out << "timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
        << "spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n";
    out << std::fixed << std::setprecision(6);
    uint64_t nextPacketId = 0;
    for (const TrackedPacket* pkt : GetSortedPackets())
    {
        WritePacketEntries(out, *pkt, nextPacketId++);
    }
}

void
MetricsTracker::WritePacketEntries(std::ofstream& out,
                                   const TrackedPacket& pkt,
                                   uint64_t packetId) const
{
    if (!pkt.transmittedOnPhy)
    {
        WriteBlockedRow(out, pkt, packetId);
        return;
    }
    for (const auto& gw : m_gateways)
    {
        auto it = pkt.gwOutcomes.find(gw.logicalId);
        if (it == pkt.gwOutcomes.end())
        {
            throw std::runtime_error("CA-004 violated: transmitted packet uid " +
                                     std::to_string(pkt.packetUid) + " has no PHY outcome at gw " +
                                     std::to_string(gw.logicalId));
        }
        WriteGatewayOutcomeRow(out, pkt, packetId, gw.logicalId, it->second);
    }
}

void
MetricsTracker::WriteBlockedRow(std::ofstream& out,
                                const TrackedPacket& pkt,
                                uint64_t packetId) const
{
    const double distM = m_nodes.at(pkt.nodeLogicalId).nearestGwDistanceM;
    out << pkt.timestampS << ',' << packetId << ',' << pkt.nodeLogicalId << ",-1," << distM << ','
        << pkt.channelHz << ',' << static_cast<uint32_t>(pkt.spreadingFactor) << ','
        << pkt.txPowerDbm << ",,,DUTY_CYCLE_BLOCKED\n";
}

void
MetricsTracker::WriteGatewayOutcomeRow(std::ofstream& out,
                                       const TrackedPacket& pkt,
                                       uint64_t packetId,
                                       uint32_t gwLogicalId,
                                       PhyPacketOutcome outcome) const
{
    const double distM = ComputeDistanceToGateway(pkt.nodeLogicalId, gwLogicalId);
    const double rssiDbm = ComputeRssiDbm(pkt, gwLogicalId);
    const double snrDb = ConvertRssiToSnrDb(rssiDbm);
    out << pkt.timestampS << ',' << packetId << ',' << pkt.nodeLogicalId << ',' << gwLogicalId
        << ',' << distM << ',' << pkt.channelHz << ',' << static_cast<uint32_t>(pkt.spreadingFactor)
        << ',' << pkt.txPowerDbm << ',' << rssiDbm << ',' << snrDb << ','
        << MapOutcomeToStatus(outcome) << '\n';
}

void
MetricsTracker::WriteNodesCsv(const std::string& filePath) const
{
    std::ofstream out(filePath, std::ios::out | std::ios::trunc);
    if (!out.is_open())
    {
        throw std::runtime_error("Failed to open nodes.csv for writing: " + filePath);
    }
    std::vector<uint64_t> generatedPerNode(m_nodes.size(), 0);
    for (const auto& kv : m_packets)
    {
        generatedPerNode.at(kv.second.nodeLogicalId)++;
    }
    out << "node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j\n";
    out << std::fixed << std::setprecision(6);
    for (const auto& rec : m_nodes)
    {
        WriteSingleNodeRow(out, rec, generatedPerNode.at(rec.logicalId));
    }
}

void
MetricsTracker::WriteSingleNodeRow(std::ofstream& out,
                                   const NodeRecord& rec,
                                   uint64_t packetsGenerated) const
{
    const uint8_t sfFinal = rec.sfFinalCaptured ? rec.sfFinal : ReadNodeSpreadingFactor(rec.node);
    const double fallbackEndJ = rec.energySource ? rec.energySource->GetRemainingEnergy() : 0.0;
    const double endJ = rec.energyEndCaptured ? rec.energyEndJ : fallbackEndJ;
    const double energyJ = std::max(0.0, rec.energyWarmupJ - endJ);
    out << rec.logicalId << ',' << rec.nearestGwDistanceM << ','
        << static_cast<uint32_t>(rec.sfInitial) << ',' << static_cast<uint32_t>(sfFinal) << ','
        << packetsGenerated << ',' << energyJ << '\n';
}

} // namespace lorawan
} // namespace ns3
