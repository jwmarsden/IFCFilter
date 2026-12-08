#pragma once

// Sign faces moved forward off their posts. A face is often modelled with its back exactly on its post's front,
// so the two flicker in a viewer, and some posts come through the plate. Forward is the side of the plate its
// legend is on: its border, symbols and text.
//
// A face's sheets layered apart. Some faces are only flat sheets in one plane, a side's plate, border, panels and
// legend all on top of one another, so they flicker against each other. Each sheet faces one side, the way its
// triangles are wound, and goes out to that side, a step further for each sheet it lies on: the plate is one
// step out, a panel on it two, the legend on the panel three.

#include <cstdint>
#include <string>
#include <unordered_set>
#include <vector>

namespace ifcfilter {

class SpfFile;

// forward-if SET.PROPERTY=VALUE MM: assemblies with this property move forward by this much
// layer-if SET.PROPERTY=VALUE MM: assemblies with this property have their sheets this far apart
struct ForwardRule {
    std::string set, property, value;
    double millimetres = 0;
};

struct Forward {
    uint64_t faces = 0;    // moved
    uint64_t unsure = 0;   // picked, but which way is forward couldn't be told, so left
    uint64_t layered = 0;  // assemblies whose sheets were layered apart
    uint64_t sheets = 0;   // sheets moved out to their side, in them
    uint64_t sheets_unsure = 0;  // sheets facing neither way, as their triangles are wound both ways, left in the middle
    uint32_t most_layers = 0;    // the most steps out a sheet went
    std::unordered_set<uint32_t> assemblies;  // layered, so their parts are merged into one, as the assembly
};

// Writes the model to path with the picked assemblies' parts placed forward and layered, if any are; nothing is
// written if not
Forward move_forward(const SpfFile& spf, const std::vector<ForwardRule>& rules, const std::vector<ForwardRule>& layers, const std::string& path);

}  // namespace ifcfilter
