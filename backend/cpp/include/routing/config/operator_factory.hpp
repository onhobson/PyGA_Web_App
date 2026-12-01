/**
 * Accepts JSON string
 * 
 * Parses JSON string
 *  Constructs ga::Operators object from JSON string
 * 
 * Return ga::Operators
 */
#ifndef ROUTING_OPERATOR_FACTORY_HPP
#define ROUTING_OPERATOR_FACTORY_HPP

#include "routing/utils/types.hpp"

#include <ga/ga.hpp>

#include <string>

namespace routing
{

ga::Operators<Route> makeOperators(const std::string& jsonString);

}

#endif
