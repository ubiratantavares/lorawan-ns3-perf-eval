/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * Spreading Factor allocation strategies implementation (RF-006, RNF-004).
 */

#include "sf-allocation-strategy.h"

#include "ns3/end-device-lorawan-mac.h"
#include "ns3/lora-net-device.h"
#include "ns3/lorawan-mac-helper.h"

namespace ns3
{
namespace lorawan
{

namespace
{

void
ConfigureEndDevicesAdrState(NodeContainer endDevices, bool adrEnabled, bool resetToDr0)
{
    for (auto it = endDevices.Begin(); it != endDevices.End(); ++it)
    {
        auto netDev = DynamicCast<LoraNetDevice>((*it)->GetDevice(0));
        auto edMac = DynamicCast<EndDeviceLorawanMac>(netDev->GetMac());
        edMac->SetUplinkAdrBit(adrEnabled);
        if (resetToDr0)
        {
            edMac->SetDataRate(0);
            edMac->SetTransmissionPowerDbm(14.0);
        }
    }
}

} // namespace

void
RandomSfStrategy::Configure(NodeContainer endDevices,
                            NodeContainer gateways,
                            Ptr<LoraChannel> /* channel */,
                            NetworkServerHelper& nsHelper) const
{
    ConfigureEndDevicesAdrState(endDevices, false, false);
    nsHelper.EnableAdr(false);
    const std::vector<double> uniformDistribution(6, 1.0 / 6.0);
    LorawanMacHelper::SetSpreadingFactorsGivenDistribution(endDevices,
                                                           gateways,
                                                           uniformDistribution);
}

std::string
RandomSfStrategy::GetName() const
{
    return "RANDOM";
}

void
DistanceSfStrategy::Configure(NodeContainer endDevices,
                              NodeContainer gateways,
                              Ptr<LoraChannel> channel,
                              NetworkServerHelper& nsHelper) const
{
    ConfigureEndDevicesAdrState(endDevices, false, false);
    nsHelper.EnableAdr(false);
    LorawanMacHelper::SetSpreadingFactorsUp(endDevices, gateways, channel);
}

std::string
DistanceSfStrategy::GetName() const
{
    return "DISTANCE";
}

void
AdrSfStrategy::Configure(NodeContainer endDevices,
                         NodeContainer /* gateways */,
                         Ptr<LoraChannel> /* channel */,
                         NetworkServerHelper& nsHelper) const
{
    ConfigureEndDevicesAdrState(endDevices, true, true);
    nsHelper.EnableAdr(true);
    nsHelper.SetAdr("ns3::AdrComponent");
}

std::string
AdrSfStrategy::GetName() const
{
    return "ADR";
}

void
FixedSf12Strategy::Configure(NodeContainer endDevices,
                             NodeContainer gateways,
                             Ptr<LoraChannel> /* channel */,
                             NetworkServerHelper& nsHelper) const
{
    ConfigureEndDevicesAdrState(endDevices, false, false);
    nsHelper.EnableAdr(false);
    const std::vector<double> fixedSf12Distribution = {0.0, 0.0, 0.0, 0.0, 0.0, 1.0};
    LorawanMacHelper::SetSpreadingFactorsGivenDistribution(endDevices,
                                                           gateways,
                                                           fixedSf12Distribution);
}

std::string
FixedSf12Strategy::GetName() const
{
    return "FIXED_SF12";
}

Ptr<ISpreadingFactorAllocationStrategy>
CreateSfAllocationStrategy(const std::string& strategyName)
{
    if (strategyName == "RANDOM")
    {
        return Create<RandomSfStrategy>();
    }
    if (strategyName == "DISTANCE")
    {
        return Create<DistanceSfStrategy>();
    }
    if (strategyName == "ADR")
    {
        return Create<AdrSfStrategy>();
    }
    if (strategyName == "FIXED_SF12")
    {
        return Create<FixedSf12Strategy>();
    }
    return nullptr;
}

} // namespace lorawan
} // namespace ns3
