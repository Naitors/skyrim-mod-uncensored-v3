Scriptname NiOverride Hidden
{Stub for compiling only. Signatures copied from expired6978/SKSE64Plugins skee64/PapyrusNiOverride.cpp. tools/wardrobe.py racemenu compares them with what is installed.}
int Function GetNumBodyOverlays() native global
int Function GetNumHandOverlays() native global
int Function GetNumFeetOverlays() native global
int Function GetNumFaceOverlays() native global
bool Function HasOverlays(ObjectReference ref) native global
Function AddOverlays(ObjectReference ref) native global
Function AddNodeOverrideString(ObjectReference ref, bool isFemale, string node, int key, int index, string value, bool persist) native global
Function AddNodeOverrideInt(ObjectReference ref, bool isFemale, string node, int key, int index, int value, bool persist) native global
Function AddNodeOverrideFloat(ObjectReference ref, bool isFemale, string node, int key, int index, float value, bool persist) native global
Function RemoveNodeOverride(ObjectReference ref, bool isFemale, string node, int key, int index) native global
