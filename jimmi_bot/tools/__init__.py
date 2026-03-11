"""
Tools package initialization.
Exports the tool registry and security constants, and imports all tool modules to register them.
"""

from jimmi_bot.tools.registry import TOOL_REGISTRY, register_tool
from jimmi_bot.tools.security import SAFE_WORKDIR, _secure_path

# Import sub-modules to trigger registration of tools
import jimmi_bot.tools.audio
import jimmi_bot.tools.office
import jimmi_bot.tools.system
import jimmi_bot.tools.web
