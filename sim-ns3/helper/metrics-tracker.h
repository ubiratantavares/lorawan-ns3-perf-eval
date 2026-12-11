/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * PHY/MAC/Energy metrics collector and CT-003 CSV exporter (RF-004, CA-002, CA-004, CA-006).
 */

#ifndef METRICS_TRACKER_H
#define METRICS_TRACKER_H

#include "ns3/energy-source-container.h"
#include "ns3/lora-channel.h"
#include "ns3/lora-packet-tracker.h"
#include "ns3/node-container.h"
#include "ns3/packet.h"
#include "ns3/ptr.h"
#include "ns3/simple-ref-count.h"

#include <cstdint>
#include <fstream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

namespace ns3
{
namespace lorawan
{

/**
 * Collects per-packet PHY/MAC outcomes and per-node steady-state energy for CT-003 export.
 */
class MetricsTracker : public SimpleRefCount<MetricsTracker>
{
  public:
    MetricsTracker() = default;
    ~MetricsTracker() = default;

    /**
     * Register nodes, channel, and energy sources, and connect PHY trace sinks.
     */
    void AttachNodes(NodeContainer endDevices,
                     NodeContainer gateways,
                     Ptr<LoraChannel> channel,
                     energy::EnergySourceContainer energySources);

    /**
     * Snapshot initial Spreading Factor of each end device after SF strategy setup.
     */
    void CaptureInitialSpreadingFactors();

    /**
     * Schedule warmup energy baseline and simulation-end steady-state snapshots (CA-006).
     */
    void ScheduleSteadyStateSnapshots(double warmupSeconds, double durationSeconds);

    /**
     * Callback target invoked by LoraMacProtocolDecorator on CannotSendBecauseDutyCycle.
     */
    void OnMacDutyCycleBlocked(uint32_t ns3NodeId, Ptr<const Packet> packet);

    /**
     * Write packets.csv and nodes.csv into outputDir conforming to CT-003.
     */
    void WriteCsvFiles(const std::string& outputDir) const;

  private:
    struct NodeRecord
    {
        uint32_t logicalId = 0;
        Ptr<Node> node = nullptr;
        Ptr<energy::EnergySource> energySource = nullptr;
        double nearestGwDistanceM = 0.0;
        uint8_t sfInitial = 12;
        uint8_t sfFinal = 12;
        bool sfFinalCaptured = false;
        double energyWarmupJ = 0.0;
        double energyEndJ = 0.0;
        bool energyEndCaptured = false;
    };

    struct GatewayRecord
    {
        uint32_t logicalId = 0;
        Ptr<Node> node = nullptr;
    };

    struct TrackedPacket
    {
        uint64_t packetUid = 0;
        double timestampS = 0.0;
        uint32_t nodeLogicalId = 0;
        uint32_t channelHz = 868100000;
        uint8_t spreadingFactor = 12;
        double txPowerDbm = 14.0;
        bool transmittedOnPhy = false;
        bool blockedByDutyCycle = false;
        std::map<uint32_t, PhyPacketOutcome> gwOutcomes;
    };

    void InitGatewayRecords(NodeContainer gateways);
    void InitNodeRecords(NodeContainer endDevices, energy::EnergySourceContainer energySources);
    void ConnectEndDevicePhyTraces();
    void ConnectGatewayPhyTraces();
    void ConnectSingleGatewayPhy(Ptr<LoraPhy> gwPhy);

    void CaptureWarmupEnergy();
    void CaptureEndSnapshots();

    void OnPhyStartSending(Ptr<const Packet> packet, uint32_t ns3NodeId);
    void OnGwReceived(Ptr<const Packet> packet, uint32_t ns3GwId);
    void OnGwInterfered(Ptr<const Packet> packet, uint32_t ns3GwId);
    void OnGwUnderSensitivity(Ptr<const Packet> packet, uint32_t ns3GwId);
    void OnGwNoMoreReceivers(Ptr<const Packet> packet, uint32_t ns3GwId);
    void OnGwLostBecauseTx(Ptr<const Packet> packet, uint32_t ns3GwId);
    void RecordGatewayOutcome(PhyPacketOutcome outcome, Ptr<const Packet> packet, uint32_t ns3GwId);

    double ComputeDistanceToGateway(uint32_t nodeLogicalId, uint32_t gwLogicalId) const;
    double ComputeNearestGatewayDistance(Ptr<Node> edNode) const;
    double ComputeRssiDbm(const TrackedPacket& pkt, uint32_t gwLogicalId) const;

    std::vector<const TrackedPacket*> GetSortedPackets() const;
    void WritePacketsCsv(const std::string& filePath) const;
    void WritePacketEntries(std::ofstream& out, const TrackedPacket& pkt, uint64_t packetId) const;
    void WriteBlockedRow(std::ofstream& out, const TrackedPacket& pkt, uint64_t packetId) const;
    void WriteGatewayOutcomeRow(std::ofstream& out,
                                const TrackedPacket& pkt,
                                uint64_t packetId,
                                uint32_t gwLogicalId,
                                PhyPacketOutcome outcome) const;
    void WriteNodesCsv(const std::string& filePath) const;
    void WriteSingleNodeRow(std::ofstream& out,
                            const NodeRecord& rec,
                            uint64_t packetsGenerated) const;

    Ptr<LoraChannel> m_channel = nullptr;
    std::vector<NodeRecord> m_nodes;
    std::vector<GatewayRecord> m_gateways;
    std::unordered_map<uint32_t, uint32_t> m_ns3ToLogicalNode;
    std::unordered_map<uint32_t, uint32_t> m_ns3ToLogicalGw;
    std::map<uint64_t, TrackedPacket> m_packets;
};

} // namespace lorawan
} // namespace ns3

#endif /* METRICS_TRACKER_H */
