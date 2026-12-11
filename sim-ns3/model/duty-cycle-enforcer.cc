/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * EU868 channel and sub-band duty-cycle configurator implementation (RF-002, RF-007, RNF-004).
 */

#include "duty-cycle-enforcer.h"

#include "ns3/end-device-lorawan-mac.h"
#include "ns3/gateway-lora-phy.h"
#include "ns3/logical-lora-channel-helper.h"
#include "ns3/logical-lora-channel.h"
#include "ns3/lora-net-device.h"
#include "ns3/lorawan-mac.h"
#include "ns3/sub-band.h"

#include <algorithm>
#include <array>

namespace ns3
{
namespace lorawan
{

namespace
{

constexpr std::array<uint32_t, 16> kEu868ChannelFrequenciesHz = {
    868100000,
    868300000,
    868500000,
    867100000,
    867300000,
    867500000,
    867700000,
    867900000,
    865100000,
    865300000,
    865500000,
    865700000,
    865900000,
    866100000,
    866300000,
    866500000,
};

void
AddEu868SubBands(Ptr<LogicalLoraChannelHelper> helper, bool dutyCycleEnabled)
{
    const double dc01 = dutyCycleEnabled ? 0.001 : 1.0;
    const double dc1 = dutyCycleEnabled ? 0.01 : 1.0;
    const double dc10 = dutyCycleEnabled ? 0.1 : 1.0;
    helper->AddSubBand(Create<SubBand>(863000000, 865000000, dc01, 14.0));
    helper->AddSubBand(Create<SubBand>(865000000, 868000000, dc1, 14.0));
    helper->AddSubBand(Create<SubBand>(868000000, 868600000, dc1, 14.0));
    helper->AddSubBand(Create<SubBand>(868700000, 869200000, dc01, 14.0));
    helper->AddSubBand(Create<SubBand>(869400000, 869650000, dc10, 27.0));
    helper->AddSubBand(Create<SubBand>(869700000, 870000000, dc1, 14.0));
}

void
PopulateEu868Channels(Ptr<LogicalLoraChannelHelper> helper, uint32_t nChannels)
{
    const uint32_t count = std::min<uint32_t>(nChannels, kEu868ChannelFrequenciesHz.size());
    for (uint32_t idx = 0; idx < count; ++idx)
    {
        auto ch = Create<LogicalLoraChannel>(kEu868ChannelFrequenciesHz.at(idx), 0, 5);
        helper->SetChannel(static_cast<uint8_t>(idx), ch);
    }
}

void
ApplyChannelHelperToNode(Ptr<Node> node, uint32_t nChannels, bool dutyCycleEnabled)
{
    auto netDev = DynamicCast<LoraNetDevice>(node->GetDevice(0));
    auto mac = netDev->GetMac();
    auto helper = Create<LogicalLoraChannelHelper>(16);
    AddEu868SubBands(helper, dutyCycleEnabled);
    PopulateEu868Channels(helper, nChannels);
    mac->SetLogicalLoraChannelHelper(helper);
}

void
ConfigureGatewayExtraFrequencies(Ptr<Node> gwNode, uint32_t nChannels)
{
    auto netDev = DynamicCast<LoraNetDevice>(gwNode->GetDevice(0));
    auto gwPhy = DynamicCast<GatewayLoraPhy>(netDev->GetPhy());
    const uint32_t limit = std::min<uint32_t>(nChannels, 8U);
    for (uint32_t idx = 3; idx < limit; ++idx)
    {
        const uint32_t freqHz = kEu868ChannelFrequenciesHz.at(idx);
        if (!gwPhy->IsOnFrequency(freqHz))
        {
            gwPhy->AddFrequency(freqHz);
        }
    }
}

} // namespace

void
DutyCycleEnforcer::Apply(NodeContainer endDevices,
                         NodeContainer gateways,
                         uint32_t nChannels,
                         bool dutyCycleEnabled) const
{
    for (auto it = endDevices.Begin(); it != endDevices.End(); ++it)
    {
        ApplyChannelHelperToNode(*it, nChannels, dutyCycleEnabled);
    }
    for (auto it = gateways.Begin(); it != gateways.End(); ++it)
    {
        ApplyChannelHelperToNode(*it, nChannels, dutyCycleEnabled);
        ConfigureGatewayExtraFrequencies(*it, nChannels);
    }
}

} // namespace lorawan
} // namespace ns3
