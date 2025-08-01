"""Define constants used throughout project."""
import os

ASSET_BUILDS_SEQUENCE = 'Asset builds'
"""str: Name of sequence where asset builds are stored in ftrack."""

ASSET_BUILD_OBJ_TYPE = 'Asset Build'
"""str: Ftrack object type associated with asset builds."""

REVIEW_COMPONENT_PREFIX = 'ftrackreview-'
"""str: Name prefix for ftrack review components."""

BUILD_TYPES = {
    'char': 'Character',
    'env': 'Environment',
    'fx': 'FX',
    'build': 'Generic',
    'dmp': 'Matte Painting',
    'pre': 'Previz',
    'prop': 'Prop',
    'rnd': 'RND',
    'vhcl': 'Vehicle'}
"""dict[str, str]: asset build type prefixes and names"""

SHOT_SEQ_REGEX = '\w+'
"""str: Regex pattern for shot and sequence names for use with Qt components."""

ASSET_BUILD_REGEX = '({0})_{1}'.format('|'.join(BUILD_TYPES.keys()), SHOT_SEQ_REGEX)
"""str: Regex pattern for asset build names for use with Qt components."""

RESOURCE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'resources')
"""str: Path to resource folder."""

ICONS_DIR = os.path.join(RESOURCE_DIR, 'icons')
"""str: Path to icons folder."""

ADD_ICON_PATH = os.path.join(ICONS_DIR, 'add_icon.png')
"""str: Path to add icon image."""

REMOVE_ICON_PATH = os.path.join(ICONS_DIR, 'remove_icon.png')
"""str: Path to remove icon image."""
