# Header stamp is host receipt time, not simultaneous acquisition.
std_msgs/Header header
uint32 sequence
uint32 timestamp_us
uint32 sweep_us
string configuration_id
uint32[8] distance_mm
bool[8] valid
uint8 OK=0
uint8 INVALID=1
uint8[8] status
