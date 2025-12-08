"""Data types for layout detection."""

from dataclasses import dataclass, field
from enum import Enum


class LayoutPattern(str, Enum):
    """Detected layout pattern type."""
    RADIAL = "radial"          # Elements arranged around a center point
    GRID = "grid"              # Elements in rows/columns
    STACKED = "stacked"        # Vertical sections (header, content, footer)
    SIDEBAR = "sidebar"        # Main content with sidebar
    FREEFORM = "freeform"      # No clear pattern detected


@dataclass
class BoundingBox:
    """Rectangular region in an image."""
    x: int
    y: int
    width: int
    height: int

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2

    @property
    def center(self) -> tuple[float, float]:
        return (self.center_x, self.center_y)

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height

    @property
    def area(self) -> int:
        return self.width * self.height


@dataclass
class AssetMatch:
    """Result of finding an asset in a screenshot."""
    asset_path: str
    asset_name: str
    bbox: BoundingBox
    confidence: float

    def to_dict(self) -> dict:
        return {
            "asset_path": self.asset_path,
            "asset_name": self.asset_name,
            "x": self.bbox.x,
            "y": self.bbox.y,
            "width": self.bbox.width,
            "height": self.bbox.height,
            "center_x": self.bbox.center_x,
            "center_y": self.bbox.center_y,
            "confidence": self.confidence,
        }


@dataclass
class ElementPosition:
    """Position of an element with layout-specific metadata."""
    asset_match: AssetMatch

    # Absolute position (always provided)
    x: int
    y: int

    # Radial positioning (only for radial layouts)
    angle_degrees: float | None = None
    distance_from_center: float | None = None

    # Grid positioning (only for grid layouts)
    grid_row: int | None = None
    grid_column: int | None = None

    # Stacked positioning (only for stacked layouts)
    section: str | None = None  # "header", "main", "footer", etc.
    vertical_order: int | None = None

    # Sidebar positioning (only for sidebar layouts)
    region: str | None = None  # "sidebar", "main"

    def to_dict(self) -> dict:
        result = {
            **self.asset_match.to_dict(),
        }

        # Add layout-specific fields only if present
        if self.angle_degrees is not None:
            result["angle_degrees"] = round(self.angle_degrees, 1)
        if self.distance_from_center is not None:
            result["distance_from_center"] = round(self.distance_from_center, 1)
        if self.grid_row is not None:
            result["grid_row"] = self.grid_row
            result["grid_column"] = self.grid_column
        if self.section is not None:
            result["section"] = self.section
            result["vertical_order"] = self.vertical_order
        if self.region is not None:
            result["region"] = self.region

        return result


@dataclass
class GridInfo:
    """Information about detected grid structure."""
    columns: int
    rows: int
    column_positions: list[float]  # X positions of column starts
    row_positions: list[float]     # Y positions of row starts
    column_widths: list[float]     # Width of each column
    row_heights: list[float]       # Height of each row
    gap_x: float                   # Horizontal gap between cells
    gap_y: float                   # Vertical gap between cells

    def to_dict(self) -> dict:
        return {
            "columns": self.columns,
            "rows": self.rows,
            "column_positions": [round(x, 1) for x in self.column_positions],
            "row_positions": [round(y, 1) for y in self.row_positions],
            "column_widths": [round(w, 1) for w in self.column_widths],
            "row_heights": [round(h, 1) for h in self.row_heights],
            "gap_x": round(self.gap_x, 1),
            "gap_y": round(self.gap_y, 1),
        }


@dataclass
class StackedInfo:
    """Information about detected stacked/vertical sections."""
    sections: list[dict]  # {"name": "header", "y_start": 0, "y_end": 80, "elements": [...]}

    def to_dict(self) -> dict:
        return {
            "sections": self.sections,
        }


@dataclass
class SidebarInfo:
    """Information about detected sidebar layout."""
    sidebar_side: str  # "left" or "right"
    sidebar_width: float
    sidebar_width_percent: float
    main_width: float
    main_width_percent: float

    def to_dict(self) -> dict:
        return {
            "sidebar_side": self.sidebar_side,
            "sidebar_width": round(self.sidebar_width, 1),
            "sidebar_width_percent": round(self.sidebar_width_percent, 1),
            "main_width": round(self.main_width, 1),
            "main_width_percent": round(self.main_width_percent, 1),
        }


@dataclass
class RadialInfo:
    """Information about detected radial layout."""
    center_x: float
    center_y: float
    center_element: AssetMatch | None
    average_radius: float

    def to_dict(self) -> dict:
        result = {
            "center_x": round(self.center_x, 1),
            "center_y": round(self.center_y, 1),
            "average_radius": round(self.average_radius, 1),
        }
        if self.center_element:
            result["center_element"] = self.center_element.to_dict()
        return result


@dataclass
class LayoutAnalysis:
    """Complete layout analysis result."""
    viewport_width: int
    viewport_height: int
    pattern: LayoutPattern
    pattern_confidence: float
    elements: list[ElementPosition]

    # Pattern-specific details (only one will be populated)
    radial_info: RadialInfo | None = None
    grid_info: GridInfo | None = None
    stacked_info: StackedInfo | None = None
    sidebar_info: SidebarInfo | None = None

    def to_dict(self) -> dict:
        result = {
            "viewport": {
                "width": self.viewport_width,
                "height": self.viewport_height,
            },
            "pattern": {
                "type": self.pattern.value,
                "confidence": round(self.pattern_confidence, 2),
            },
            "elements": [e.to_dict() for e in self.elements],
        }

        # Add pattern-specific info
        if self.radial_info:
            result["radial"] = self.radial_info.to_dict()
        if self.grid_info:
            result["grid"] = self.grid_info.to_dict()
        if self.stacked_info:
            result["stacked"] = self.stacked_info.to_dict()
        if self.sidebar_info:
            result["sidebar"] = self.sidebar_info.to_dict()

        return result
