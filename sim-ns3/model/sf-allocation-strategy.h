/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * Spreading Factor allocation strategies (RF-006, ADR-002, ADR-003, RNF-004).
 */

#ifndef SF_ALLOCATION_STRATEGY_H
#define SF_ALLOCATION_STRATEGY_H

#include "ns3/lora-channel.h"
#include "ns3/network-server-helper.h"
#include "ns3/node-container.h"
#include "ns3/ptr.h"
#include "ns3/simple-ref-count.h"

#include <string>

namespace ns3
{
namespace lorawan
{

/**
 * Abstract strategy interface (OCP/DIP) for initial and dynamic SF assignment (RF-006).
 */
class ISpreadingFactorAllocationStrategy : public SimpleRefCount<ISpreadingFactorAllocationStrategy>
{
  public:
    virtual ~ISpreadingFactorAllocationStrategy() = default;

    virtual void Configure(NodeContainer endDevices,
                           NodeContainer gateways,
                           Ptr<LoraChannel> channel,
                           NetworkServerHelper& nsHelper) const = 0;

    virtual std::string GetName() const = 0;
};

/**
 * Uniform random static SF assignment across SF7..SF12 (CT-001: RANDOM).
 */
class RandomSfStrategy : public ISpreadingFactorAllocationStrategy
{
  public:
    void Configure(NodeContainer endDevices,
                   NodeContainer gateways,
                   Ptr<LoraChannel> channel,
                   NetworkServerHelper& nsHelper) const override;

    std::string GetName() const override;
};

/**
 * Link-budget distance-based static SF assignment (CT-001: DISTANCE).
 */
class DistanceSfStrategy : public ISpreadingFactorAllocationStrategy
{
  public:
    void Configure(NodeContainer endDevices,
                   NodeContainer gateways,
                   Ptr<LoraChannel> channel,
                   NetworkServerHelper& nsHelper) const override;

    std::string GetName() const override;
};

/**
 * Dynamic Network-Server Adaptive Data Rate starting at DR0/SF12 (CT-001: ADR).
 */
class AdrSfStrategy : public ISpreadingFactorAllocationStrategy
{
  public:
    void Configure(NodeContainer endDevices,
                   NodeContainer gateways,
                   Ptr<LoraChannel> channel,
                   NetworkServerHelper& nsHelper) const override;

    std::string GetName() const override;
};

/**
 * Degenerate worst-case Time-on-Air strategy with all nodes fixed at SF12 (CT-001: FIXED_SF12).
 */
class FixedSf12Strategy : public ISpreadingFactorAllocationStrategy
{
  public:
    void Configure(NodeContainer endDevices,
                   NodeContainer gateways,
                   Ptr<LoraChannel> channel,
                   NetworkServerHelper& nsHelper) const override;

    std::string GetName() const override;
};

/**
 * Factory creating an SF strategy from CT-001 sf_strategy identifier, or nullptr if invalid.
 */
Ptr<ISpreadingFactorAllocationStrategy> CreateSfAllocationStrategy(const std::string& strategyName);

} // namespace lorawan
} // namespace ns3

#endif /* SF_ALLOCATION_STRATEGY_H */
