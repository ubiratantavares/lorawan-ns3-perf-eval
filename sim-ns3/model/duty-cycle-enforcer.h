/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * EU868 channel and sub-band duty-cycle configurator (RF-002, RF-007, ADR-003, RNF-004).
 */

#ifndef DUTY_CYCLE_ENFORCER_H
#define DUTY_CYCLE_ENFORCER_H

#include "ns3/node-container.h"
#include "ns3/simple-ref-count.h"

#include <cstdint>

namespace ns3
{
namespace lorawan
{

/**
 * Single-responsibility configurator enabling or disabling ETSI EU868 sub-band duty cycle (RF-007).
 */
class DutyCycleEnforcer : public SimpleRefCount<DutyCycleEnforcer>
{
  public:
    DutyCycleEnforcer() = default;
    ~DutyCycleEnforcer() = default;

    /**
     * Configure EU868 logical channels and sub-band duty-cycle limits on end devices and gateways.
     */
    void Apply(NodeContainer endDevices,
               NodeContainer gateways,
               uint32_t nChannels,
               bool dutyCycleEnabled) const;
};

} // namespace lorawan
} // namespace ns3

#endif /* DUTY_CYCLE_ENFORCER_H */
