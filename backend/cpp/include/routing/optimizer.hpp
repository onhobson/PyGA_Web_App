#ifndef ROUTING_OPTIMIZER_HPP
#define ROUTING_OPTIMIZER_HPP

#include "routing/config.hpp"
#include "routing/result.hpp"
#include "routing/utils/types.hpp"

#include <functional>
#include <string>

namespace routing
{

// Function ptr to hold Python callback
using ProgressCallback = std::function<void(const Route&, Fitness, std::size_t)>;

struct RoutingOptimizer
{
    CostMatrix costs;
    RoutingConfig config;
    std::string operatorsJson;
    std::string terminationJson;

    RoutingResult run(ProgressCallback callback);
};

}

#endif
