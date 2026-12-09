#include <vector>

#include "hardware_interface/system_interface.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"

namespace bev_hardware
{
// Deliberately exports no handles. Replace only after bench validation of an
// actual transport, command limits, feedback, and the independent stop circuit.
class LockedSystem final : public hardware_interface::SystemInterface
{
public:
  hardware_interface::CallbackReturn on_init(
    const hardware_interface::HardwareInfo & info) override
  {
    if (SystemInterface::on_init(info) != hardware_interface::CallbackReturn::SUCCESS) {
      return hardware_interface::CallbackReturn::ERROR;
    }
    RCLCPP_ERROR(rclcpp::get_logger("bev_hardware"),
      "Actuation locked: there is no validated driver transport or actuator configuration");
    return hardware_interface::CallbackReturn::ERROR;
  }

  std::vector<hardware_interface::StateInterface> export_state_interfaces() override {return {};}
  std::vector<hardware_interface::CommandInterface> export_command_interfaces() override {return {};}

  hardware_interface::return_type read(const rclcpp::Time &, const rclcpp::Duration &) override
  {
    return hardware_interface::return_type::ERROR;
  }

  hardware_interface::return_type write(const rclcpp::Time &, const rclcpp::Duration &) override
  {
    return hardware_interface::return_type::ERROR;
  }
};
}  // namespace bev_hardware

PLUGINLIB_EXPORT_CLASS(bev_hardware::LockedSystem, hardware_interface::SystemInterface)
