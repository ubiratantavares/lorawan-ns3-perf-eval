/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * Parameterized LoRaWAN Class A evaluation scenario (CT-001 -> CT-003, RF-001..004, RF-006..007).
 */

#include "duty-cycle-enforcer.h"
#include "lora-mac-protocol-decorator.h"
#include "metrics-tracker.h"
#include "sf-allocation-strategy.h"

#include "ns3/basic-energy-source-helper.h"
#include "ns3/building-allocator.h"
#include "ns3/building-penetration-loss.h"
#include "ns3/buildings-helper.h"
#include "ns3/command-line.h"
#include "ns3/config.h"
#include "ns3/constant-position-mobility-model.h"
#include "ns3/correlated-shadowing-propagation-loss-model.h"
#include "ns3/double.h"
#include "ns3/forwarder-helper.h"
#include "ns3/hex-grid-position-allocator.h"
#include "ns3/integer.h"
#include "ns3/lora-channel.h"
#include "ns3/lora-device-address-generator.h"
#include "ns3/lora-helper.h"
#include "ns3/lora-phy-helper.h"
#include "ns3/lora-radio-energy-model-helper.h"
#include "ns3/lorawan-mac-helper.h"
#include "ns3/mobility-helper.h"
#include "ns3/network-server-helper.h"
#include "ns3/periodic-sender-helper.h"
#include "ns3/point-to-point-helper.h"
#include "ns3/propagation-delay-model.h"
#include "ns3/propagation-loss-model.h"
#include "ns3/rng-seed-manager.h"
#include "ns3/simulator.h"
#include "ns3/string.h"
#include "ns3/uinteger.h"

#include <cstdint>
#include <iostream>
#include <string>

using namespace ns3;
using namespace ns3::lorawan;

namespace
{

struct ScenarioConfig
{
    std::string scenarioId = "default_scenario";
    double durationSeconds = 6600.0;
    double warmupSeconds = 3000.0;
    double radiusM = 2000.0;
    uint32_t nGateways = 1;
    uint32_t nDevices = 100;
    std::string region = "EU868";
    uint32_t nChannels = 3;
    std::string sfStrategy = "ADR";
    bool dutyCycleEnabled = true;
    bool realisticChannel = false;
    double appPeriodS = 600.0;
    uint32_t payloadBytes = 20;
    uint32_t rngSeed = 1;
    uint64_t rngRun = 1;
    std::string outputDir = ".";
    int adrHistoryRange = 4;
};

void
BindTopologyAndTimeArgs(CommandLine& cmd, ScenarioConfig& cfg)
{
    cmd.AddValue("scenarioId", "CT-001 scenario identifier", cfg.scenarioId);
    cmd.AddValue("durationSeconds", "Total simulation time in seconds", cfg.durationSeconds);
    cmd.AddValue("warmupSeconds", "Warm-up transient duration in seconds", cfg.warmupSeconds);
    cmd.AddValue("radiusM", "Cell disc radius in meters [100..10000]", cfg.radiusM);
    cmd.AddValue("nGateways", "Number of gateways (>= 1)", cfg.nGateways);
    cmd.AddValue("nDevices", "Number of Class A end devices (>= 1)", cfg.nDevices);
    cmd.AddValue("outputDir", "Directory for packets.csv and nodes.csv", cfg.outputDir);
}

void
BindLoraAndTrafficArgs(CommandLine& cmd, ScenarioConfig& cfg)
{
    cmd.AddValue("region", "LoRaWAN regional band (EU868)", cfg.region);
    cmd.AddValue("nChannels",
                 "Number of active EU868 channels [1..8] (SX1301 limit)",
                 cfg.nChannels);
    cmd.AddValue("sfStrategy", "SF strategy (RANDOM|DISTANCE|ADR|FIXED_SF12)", cfg.sfStrategy);
    cmd.AddValue("dutyCycleEnabled", "Enable 1% sub-band duty cycle", cfg.dutyCycleEnabled);
    cmd.AddValue("realisticChannel", "Enable shadowing and building loss", cfg.realisticChannel);
    cmd.AddValue("appPeriodS", "Application periodic interval in seconds", cfg.appPeriodS);
    cmd.AddValue("payloadBytes", "Application payload size in bytes [1..222]", cfg.payloadBytes);
    cmd.AddValue("rngSeed", "ns-3 master RNG seed (>= 1)", cfg.rngSeed);
    cmd.AddValue("rngRun", "ns-3 independent replication run (>= 1)", cfg.rngRun);
    cmd.AddValue("adrHistoryRange", "AdrComponent packet history window", cfg.adrHistoryRange);
}

bool
ValidateTimeAndTopology(const ScenarioConfig& cfg)
{
    const bool idsOk = !cfg.scenarioId.empty() && !cfg.outputDir.empty();
    const bool timeOk = cfg.durationSeconds > 0.0 && cfg.warmupSeconds >= 0.0 &&
                        cfg.warmupSeconds < cfg.durationSeconds;
    const bool topoOk =
        cfg.radiusM >= 100.0 && cfg.radiusM <= 10000.0 && cfg.nGateways >= 1 && cfg.nDevices >= 1;
    return idsOk && timeOk && topoOk;
}

bool
ValidateLoraAndStochastic(const ScenarioConfig& cfg)
{
    const bool loraOk = cfg.region == "EU868" && cfg.nChannels >= 1 && cfg.nChannels <= 8 &&
                        CreateSfAllocationStrategy(cfg.sfStrategy) != nullptr;
    const bool trafficOk = cfg.appPeriodS > 0.0 && cfg.payloadBytes >= 1 && cfg.payloadBytes <= 222;
    const bool rngOk = cfg.rngSeed >= 1 && cfg.rngRun >= 1 && cfg.adrHistoryRange >= 1 &&
                       cfg.adrHistoryRange <= 100;
    return loraOk && trafficOk && rngOk;
}

Ptr<LoraChannel>
BuildWirelessChannel(bool realisticChannel)
{
    auto loss = CreateObject<LogDistancePropagationLossModel>();
    loss->SetPathLossExponent(3.76);
    loss->SetReference(1.0, 7.7);
    if (realisticChannel)
    {
        auto shadowing = CreateObject<CorrelatedShadowingPropagationLossModel>();
        auto buildingLoss = CreateObject<BuildingPenetrationLoss>();
        loss->SetNext(shadowing);
        shadowing->SetNext(buildingLoss);
    }
    auto delay = CreateObject<ConstantSpeedPropagationDelayModel>();
    return CreateObject<LoraChannel>(loss, delay);
}

void
SetConstantNodeHeight(NodeContainer nodes, double heightM)
{
    for (auto it = nodes.Begin(); it != nodes.End(); ++it)
    {
        auto mob = (*it)->GetObject<MobilityModel>();
        Vector pos = mob->GetPosition();
        pos.z = heightM;
        mob->SetPosition(pos);
    }
}

NodeContainer
CreatePositionedEndDevices(uint32_t nDevices, double radiusM)
{
    NodeContainer endDevices;
    endDevices.Create(nDevices);
    MobilityHelper mobility;
    mobility.SetPositionAllocator("ns3::UniformDiscPositionAllocator",
                                  "rho",
                                  DoubleValue(radiusM),
                                  "X",
                                  DoubleValue(0.0),
                                  "Y",
                                  DoubleValue(0.0));
    mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mobility.Install(endDevices);
    SetConstantNodeHeight(endDevices, 1.2);
    return endDevices;
}

NodeContainer
CreatePositionedGateways(uint32_t nGateways, double radiusM)
{
    NodeContainer gateways;
    gateways.Create(nGateways);
    MobilityHelper mobility;
    if (nGateways == 1)
    {
        auto alloc = CreateObject<ListPositionAllocator>();
        alloc->Add(Vector(0.0, 0.0, 15.0));
        mobility.SetPositionAllocator(alloc);
    }
    else
    {
        mobility.SetPositionAllocator(CreateObject<HexGridPositionAllocator>(radiusM / 2.0));
    }
    mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mobility.Install(gateways);
    SetConstantNodeHeight(gateways, 15.0);
    return gateways;
}

Ptr<GridBuildingAllocator>
CreateBuildingGridAllocator(int gridW, int gridH)
{
    auto grid = CreateObject<GridBuildingAllocator>();
    grid->SetAttribute("GridWidth", UintegerValue(gridW));
    grid->SetAttribute("LengthX", DoubleValue(130.0));
    grid->SetAttribute("LengthY", DoubleValue(64.0));
    grid->SetAttribute("DeltaX", DoubleValue(32.0));
    grid->SetAttribute("DeltaY", DoubleValue(17.0));
    grid->SetAttribute("Height", DoubleValue(6.0));
    grid->SetAttribute("MinX", DoubleValue(-gridW * 162.0 / 2.0 + 16.0));
    grid->SetAttribute("MinY", DoubleValue(-gridH * 81.0 / 2.0 + 8.5));
    return grid;
}

void
InstallUrbanBuildingsIfEnabled(bool realisticChannel,
                               double radiusM,
                               NodeContainer endDevices,
                               NodeContainer gateways)
{
    if (!realisticChannel)
    {
        return;
    }
    const int gridW = static_cast<int>(2.0 * radiusM / 162.0);
    const int gridH = static_cast<int>(2.0 * radiusM / 81.0);
    CreateBuildingGridAllocator(gridW, gridH)->Create(gridW * gridH);
    BuildingsHelper::Install(endDevices);
    BuildingsHelper::Install(gateways);
}

NetDeviceContainer
InstallLoraDevices(Ptr<LoraChannel> channel, NodeContainer endDevices, NodeContainer gateways)
{
    LoraPhyHelper phyHelper;
    phyHelper.SetChannel(channel);
    LorawanMacHelper macHelper;
    macHelper.SetRegion(LorawanMacHelper::EU);
    LoraHelper helper;
    auto addrGen = CreateObject<LoraDeviceAddressGenerator>(54, 1864);
    macHelper.SetAddressGenerator(addrGen);
    phyHelper.SetDeviceType(LoraPhyHelper::ED);
    macHelper.SetDeviceType(LorawanMacHelper::ED_A);
    NetDeviceContainer edDevs = helper.Install(phyHelper, macHelper, endDevices);
    phyHelper.SetDeviceType(LoraPhyHelper::GW);
    macHelper.SetDeviceType(LorawanMacHelper::GW);
    helper.Install(phyHelper, macHelper, gateways);
    return edDevs;
}

energy::EnergySourceContainer
InstallEndDeviceEnergy(NodeContainer endDevices, NetDeviceContainer edNetDevices)
{
    BasicEnergySourceHelper basicSourceHelper;
    basicSourceHelper.Set("BasicEnergySourceInitialEnergyJ", DoubleValue(100000.0));
    basicSourceHelper.Set("BasicEnergySupplyVoltageV", DoubleValue(3.3));
    energy::EnergySourceContainer sources = basicSourceHelper.Install(endDevices);
    LoraRadioEnergyModelHelper radioEnergyHelper;
    radioEnergyHelper.SetTxCurrentModel("ns3::LinearLoraTxCurrentModel");
    radioEnergyHelper.Install(edNetDevices, sources);
    return sources;
}

void
InstallPeriodicTraffic(NodeContainer endDevices, const ScenarioConfig& cfg)
{
    PeriodicSenderHelper appHelper;
    appHelper.SetPeriod(Seconds(cfg.appPeriodS));
    appHelper.SetPacketSize(static_cast<uint8_t>(cfg.payloadBytes));
    ApplicationContainer apps = appHelper.Install(endDevices);
    apps.Start(Time(0));
    apps.Stop(Seconds(cfg.durationSeconds));
}

void
InstallBackhaulAndNetworkServer(NodeContainer endDevices,
                                NodeContainer gateways,
                                NetworkServerHelper& nsHelper)
{
    Ptr<Node> networkServer = CreateObject<Node>();
    PointToPointHelper p2p;
    p2p.SetDeviceAttribute("DataRate", StringValue("5Mbps"));
    p2p.SetChannelAttribute("Delay", StringValue("2ms"));
    P2PGwRegistration_t gwRegistration;
    for (auto gw = gateways.Begin(); gw != gateways.End(); ++gw)
    {
        auto devs = p2p.Install(networkServer, *gw);
        auto serverDev = DynamicCast<PointToPointNetDevice>(devs.Get(0));
        gwRegistration.emplace_back(serverDev, *gw);
    }
    nsHelper.SetGatewaysP2P(gwRegistration);
    nsHelper.SetEndDevices(endDevices);
    nsHelper.Install(networkServer);
    ForwarderHelper forwarderHelper;
    forwarderHelper.Install(gateways);
}

void
WireInstrumentation(Ptr<MetricsTracker> tracker,
                    NodeContainer endDevices,
                    NodeContainer gateways,
                    Ptr<LoraChannel> channel,
                    energy::EnergySourceContainer sources,
                    const ScenarioConfig& cfg)
{
    tracker->AttachNodes(endDevices, gateways, channel, sources);
    tracker->CaptureInitialSpreadingFactors();
    tracker->ScheduleSteadyStateSnapshots(cfg.warmupSeconds, cfg.durationSeconds);
    auto decorator = Create<LoraMacProtocolDecorator>();
    decorator->AttachDutyCycleMonitor(
        endDevices,
        MakeCallback(&MetricsTracker::OnMacDutyCycleBlocked, tracker));
}

void
RunAndExportSimulation(Ptr<MetricsTracker> tracker, const ScenarioConfig& cfg)
{
    Simulator::Stop(Seconds(cfg.durationSeconds + 300.0));
    Simulator::Run();
    tracker->WriteCsvFiles(cfg.outputDir);
    Simulator::Destroy();
}

void
ExecuteScenario(const ScenarioConfig& cfg)
{
    RngSeedManager::SetSeed(cfg.rngSeed);
    RngSeedManager::SetRun(cfg.rngRun);
    Config::SetDefault("ns3::AdrComponent::HistoryRange", IntegerValue(cfg.adrHistoryRange));
    Ptr<LoraChannel> channel = BuildWirelessChannel(cfg.realisticChannel);
    NodeContainer gateways = CreatePositionedGateways(cfg.nGateways, cfg.radiusM);
    NodeContainer endDevices = CreatePositionedEndDevices(cfg.nDevices, cfg.radiusM);
    InstallUrbanBuildingsIfEnabled(cfg.realisticChannel, cfg.radiusM, endDevices, gateways);
    NetDeviceContainer edNetDevs = InstallLoraDevices(channel, endDevices, gateways);
    Create<DutyCycleEnforcer>()->Apply(endDevices, gateways, cfg.nChannels, cfg.dutyCycleEnabled);
    NetworkServerHelper nsHelper;
    CreateSfAllocationStrategy(cfg.sfStrategy)->Configure(endDevices, gateways, channel, nsHelper);
    auto sources = InstallEndDeviceEnergy(endDevices, edNetDevs);
    auto tracker = Create<MetricsTracker>();
    WireInstrumentation(tracker, endDevices, gateways, channel, sources, cfg);
    InstallPeriodicTraffic(endDevices, cfg);
    InstallBackhaulAndNetworkServer(endDevices, gateways, nsHelper);
    RunAndExportSimulation(tracker, cfg);
}

} // namespace

int
main(int argc, char* argv[])
{
    ScenarioConfig cfg;
    CommandLine cmd(__FILE__);
    BindTopologyAndTimeArgs(cmd, cfg);
    BindLoraAndTrafficArgs(cmd, cfg);
    cmd.Parse(argc, argv);
    if (!ValidateTimeAndTopology(cfg) || !ValidateLoraAndStochastic(cfg))
    {
        std::cerr << "Invalid CT-001 scenario parameters or warmupSeconds >= durationSeconds\n";
        return 1;
    }
    ExecuteScenario(cfg);
    return 0;
}
