#ifndef ROUTING_CONFIG_HPP
#define ROUTING_CONFIG_HPP

#include "routing/utils/types.hpp"

namespace routing
{

struct RoutingConfig
{
    std::size_t populationSize;
    std::size_t eliteCount;
    std::size_t tournamentSize;
    std::size_t callbackInterval;
    double crossoverRate;
};

}


#endif
