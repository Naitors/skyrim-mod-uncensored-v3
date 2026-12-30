// A second opinion on our mesh files, from a library we didn't write: nifly, which BodySlide and Outfit Studio use.
// Loads each file, counts what it understands, saves it again and reports. Built by tools/bootstrap.sh, run by checks/files.py.
#include "NifFile.hpp"
#include "bhk.hpp"
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <sstream>
using namespace nifly;
int main(int n, char** a) {
    int bad = 0, shapes = 0, bodies = 0, same = 0; size_t tris = 0;
    for (int i = 1; i < n; i++) {
        std::ifstream f(a[i], std::ios::binary); std::string raw((std::istreambuf_iterator<char>(f)), {}); std::istringstream in(raw); NifFile nif; int r = nif.Load(in);
        std::string why;
        if (r) why = "will not load"; else if (nif.HasUnknown()) why = "has blocks it does not know"; else if (!nif.GetHeader().GetVersion().IsSSE()) why = "is not an SE file"; else if (!nif.GetRootNode()) why = "has no root";
        if (why.empty()) {
            for (auto s : nif.GetShapes()) {
                shapes++; std::vector<Triangle> t; s->GetTriangles(t); tris += t.size(); auto v = s->GetNumVertices();
                if (t.empty() || !v) why = "has an empty shape"; for (auto& q : t) if (q.p1 >= v || q.p2 >= v || q.p3 >= v) why = "points at a vertex that isn't there";
                if (!nif.GetShader(s)) why = "has a shape with no shader"; if (s->GetBounds().radius <= 0) why = "has no bounds";
            }
            auto& h = nif.GetHeader(); for (uint32_t b = 0; b < h.GetNumBlocks(); b++) { auto c = h.GetBlock<bhkRigidBody>(b); if (c) { bodies++; if (c->shapeRef.IsEmpty()) why = "has a body with no shape"; } }
            std::ostringstream out; NifSaveOptions o; o.optimize = false; o.sortBlocks = false; if (nif.Save(out, o)) why = "will not save"; same += out.str().size() == raw.size();
        }
        if (!why.empty()) { bad++; std::cout << a[i] << " " << why << "\n"; }
    }
    std::cout << "files " << n - 1 << " bad " << bad << " shapes " << shapes << " triangles " << tris << " bodies " << bodies << " same size after a round trip " << same << "\n"; return bad != 0;
}
