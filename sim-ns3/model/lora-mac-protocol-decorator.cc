/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * Non-intrusive MAC trace decorator implementation (RF-004, RF-007, RNF-004).
 */

#include "lora-mac-protocol-decorator.h"

#include "ns3/lora-net-device.h"
#include "ns3/lorawan-mac.h"

namespace ns3
{
namespace lorawan
{

namespace
{

void
RelayDutyCycleEvent(LoraMacProtocolDecorator::DutyCycleTraceSink sink,
                    uint32_t nodeId,
                    Ptr<const Packet> packet)
{
    if (!sink.IsNull())
    {
        sink(nodeId, packet);
    }
}

} // namespace

void
LoraMacProtocolDecorator::AttachDutyCycleMonitor(NodeContainer endDevices,
                                                 DutyCycleTraceSink sink) const
{
    for (auto it = endDevices.Begin(); it != endDevices.End(); ++it)
    {
        Ptr<Node> node = *it;
        auto netDev = DynamicCast<LoraNetDevice>(node->GetDevice(0));
        Ptr<LorawanMac> mac = netDev->GetMac();
        mac->TraceConnectWithoutContext(
            "CannotSendBecauseDutyCycle",
            MakeBoundCallback(&RelayDutyCycleEvent, sink, node->GetId()));
    }
}

} // namespace lorawan
} // namespace ns3
