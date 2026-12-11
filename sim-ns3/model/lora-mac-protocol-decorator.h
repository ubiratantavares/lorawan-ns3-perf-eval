/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * Non-intrusive MAC trace decorator for CannotSendBecauseDutyCycle (RF-004, RF-007, RNF-004).
 */

#ifndef LORA_MAC_PROTOCOL_DECORATOR_H
#define LORA_MAC_PROTOCOL_DECORATOR_H

#include "ns3/callback.h"
#include "ns3/node-container.h"
#include "ns3/packet.h"
#include "ns3/ptr.h"
#include "ns3/simple-ref-count.h"

#include <cstdint>

namespace ns3
{
namespace lorawan
{

/**
 * Connects LorawanMac::CannotSendBecauseDutyCycle trace sources with bound end-device node IDs.
 */
class LoraMacProtocolDecorator : public SimpleRefCount<LoraMacProtocolDecorator>
{
  public:
    using DutyCycleTraceSink = Callback<void, uint32_t, Ptr<const Packet>>;

    LoraMacProtocolDecorator() = default;
    ~LoraMacProtocolDecorator() = default;

    /**
     * Attach sink to CannotSendBecauseDutyCycle on every end device in the container.
     */
    void AttachDutyCycleMonitor(NodeContainer endDevices, DutyCycleTraceSink sink) const;
};

} // namespace lorawan
} // namespace ns3

#endif /* LORA_MAC_PROTOCOL_DECORATOR_H */
