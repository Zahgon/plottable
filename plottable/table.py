"""Module containing Table Class to plot matplotlib tables."""

from __future__ import annotations

from numbers import Number
from typing import Any, Callable, Dict, List, Tuple

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd

from .cell import Column, Row, SubplotCell, TextCell, create_cell
from .column_def import ColumnDefinition, ColumnType
from .font import contrasting_font_color
from .formatters import apply_formatter
from .helpers import _replace_lw_key


class Table:
    """Class to plot a beautiful matplotlib table.

    Args:
        df (pd.DataFrame):
            A pandas DataFrame with your table data
        ax (mpl.axes.Axes, optional):
            matplotlib axes. Defaults to None.
        index_col (str, optional):
            column to set as the DataFrame index. Defaults to None.
        columns (List[str], optional):
            columns to use. If None defaults to all columns.
        column_definitions (List[plottable.column_def.ColumnDefinition], optional):
            ColumnDefinitions for columns that should be styled. Defaults to None.
        textprops (Dict[str, Any], optional):
            textprops are passed to each TextCells matplotlib.pyplot.text. Defaults to {}.
        cell_kw (Dict[str, Any], optional):
            cell_kw are passed to to each cells matplotlib.patches.Rectangle patch.
            Defaults to {}.
        col_label_cell_kw (Dict[str, Any], optional):
            col_label_cell_kw are passed to to each ColumnLabels cells
            matplotlib.patches.Rectangle patch. Defaults to {}.
        col_label_divider (bool, optional):
            Whether to plot a divider line below the column labels. Defaults to True.
        col_label_divider_kw (Dict[str, Any], optional):
            col_label_divider_kw are passed to plt.plot. Defaults to {}.
        footer_divider (bool, optional):
            Whether to plot a divider line below the table. Defaults to False.
        footer_divider_kw (Dict[str, Any], optional):
            footer_divider_kw are passed to plt.plot. Defaults to {}.
        row_dividers (bool, optional):
            Whether to plot divider lines between rows. Defaults to True.
        row_divider_kw (Dict[str, Any], optional):
            row_divider_kw are passed to plt.plot. Defaults to {}.
        column_border_kw (Dict[str, Any], optional):
            column_border_kw are passed to plt.plot. Defaults to {}.
        even_row_color (str | Tuple, optional):
            facecolor of the even row cell's patches. Top Row has an even (0) index.
        odd_row_color (str | Tuple, optional):
            facecolor of the even row cell's patches. Top Row has an even (0) index.

    Examples
    --------

    >>> import matplotlib.pyplot as plt
    >>> import numpy as np
    >>> import pandas as pd
    >>>
    >>> from plottable import Table
    >>>
    >>> d = pd.DataFrame(np.random.random((10, 5)), columns=["A", "B", "C", "D", "E"]).round(2)
    >>> fig, ax = plt.subplots(figsize=(5, 8))
    >>> tab = Table(d)
    >>>
    >>> plt.show()

    """

    def __init__(
        self,
        df: pd.DataFrame,
        ax: mpl.axes.Axes = None,
        index_col: str = None,
        columns: List[str] = None,
        column_definitions: List[ColumnDefinition] = None,
        textprops: Dict[str, Any] = {},
        cell_kw: Dict[str, Any] = {},
        col_label_cell_kw: Dict[str, Any] = {},
        col_label_divider: bool = True,
        footer_divider: bool = False,
        row_dividers: bool = True,
        row_divider_kw: Dict[str, Any] = {},
        col_label_divider_kw: Dict[str, Any] = {},
        footer_divider_kw: Dict[str, Any] = {},
        column_border_kw: Dict[str, Any] = {},
        even_row_color: str | Tuple = None,
        odd_row_color: str | Tuple = None,
    ):

        if index_col is not None:
            if index_col in df.columns:
                df = df.set_index(index_col)
            else:
                raise KeyError(
                    f"The index_col `{index_col}` you provided does not exist."
                )
            self.index_col = index_col

        if columns is not None:
            self.df = df[columns]
        else:
            self.df = df

        if self.df.index.name is None:
            self.df.index.name = "index"

        self.ax = ax or plt.gca()
        self.figure = self.ax.figure

        self.n_rows, self.n_cols = self.df.shape

        self.column_names = [self.df.index.name] + list(self.df.columns)
        self._init_column_definitions(column_definitions)

        self.column_name_to_idx = {col: i for i, col in enumerate(self.column_names)}
        self.cell_kw = cell_kw
        self.col_label_cell_kw = col_label_cell_kw
        self.textprops = textprops
        if "ha" not in textprops:
            self.textprops.update({"ha": "right"})

        self.cells = {}
        self._init_columns()
        self._init_rows()
        self.ax.axis("off")

        self.set_alternating_row_colors(even_row_color, odd_row_color)
        self._apply_column_formatters()
        self._apply_column_cmaps()
        self._apply_column_text_cmaps()

        self._plot_col_group_labels()

        ymax = self.n_rows

        if col_label_divider:
            self._plot_col_label_divider(**col_label_divider_kw)
        if footer_divider:
            self._plot_footer_divider(**footer_divider_kw)
        if row_dividers:
            self._plot_row_dividers(**row_divider_kw)
        self._plot_column_borders(**column_border_kw)

        self.ax.set_xlim(-0.025, sum(self._get_column_widths()) + 0.025)
        if self.col_group_cells:
            miny = -2
        else:
            miny = -1

        self.ax.set_ylim(miny - 0.025, ymax + 0.05)
        self.ax.invert_yaxis()

        self._make_subplots()

    def _init_column_definitions(
        self, column_definitions: List[ColumnDefinition]
    ) -> None:
        """Initializes the Tables ColumnDefinitions.

        Args:
            column_definitions (List[ColumnDefinition]):
                List of ColumnDefinitions
        """
        pass

    def _get_column_titles(self) -> List[str]:
        """Returns a List of Column Titles.

        Returns:
            List[str]: List of Column Titles
        """
        pass

    def _get_col_groups(self) -> set[str]:
        """Gets the column_groups from the ColumnDefinitions.

        Returns:
            set[str]: a set of column group names
        """
        pass

    def _get_non_group_colnames(self) -> set[str]:
        """Gets the column_names that have no column_group.

        Returns:
            set[str]: a set of column names
        """
        pass

    def _plot_col_group_labels(self) -> None:
        """Plots the column group labels."""
        pass

    def _plot_col_label_divider(self, **kwargs):
        """Plots a line below the column labels."""
        pass

    def _plot_footer_divider(self, **kwargs):
        """Plots a line below the bottom TableRow."""
        pass

    def _plot_row_dividers(self, **kwargs):
        """Plots lines between all TableRows."""
        pass

    def _plot_column_borders(self, **kwargs):
        """Plots lines between all TableColumns where "border" is defined."""
        pass

    def _init_columns(self):
        """Initializes the Tables columns."""
        pass

    def _init_rows(self):
        """Initializes the Tables Rows."""
        pass

    def get_column(self, name: str) -> Column:
        """Gets a Column by its column_name.

        Args:
            name (str): the column_name in the df.

        Returns:
            Column: A Column of the Table
        """
        pass

    def get_column_by_index(self, index: int) -> Column:
        """Gets a Column by its numeric index.

        Args:
            index (int): numeric index

        Returns:
            Column: A Column of the Table
        """
        pass

    def get_even_rows(self) -> List[Row]:
        pass

    def get_odd_rows(self) -> List[Row]:
        pass

    def set_alternating_row_colors(
        self, color: str | Tuple[float] = None, color2: str | Tuple[float] = None
    ) -> Table:
        """Sets the color of even row's rectangle patches to `color`.

        Args:
            color (str): color recognized by matplotlib for the even rows 0 ...
            color2 (str): color recognized by matplotlib for the odd rows 1 ...

        Returns:
            Table: plottable.table.Table
        """
        pass

    def _get_column_widths(self):
        """Gets the Column Widths."""
        pass

    def _get_col_label_row(self, idx: int, content: List[str | Number]) -> Row:
        """Creates the Column Label Row.

        Args:
            idx (int): index of the Row
            content (List[str  |  Number]): content that is plotted as text.

        Returns:
            Row: Column Label Row
        """
        pass

    def _get_subplot_cells(self) -> Dict[Tuple[int, int], SubplotCell]:
        pass

    def _make_subplots(self) -> None:
        pass

    def _get_column_textprops(self, col_def: ColumnDefinition) -> Dict[str, Any]:
        pass

    def _get_row(self, idx: int, content: List[str | Number]) -> Row:
        pass

    def _apply_column_formatters(self) -> None:
        pass

    def _apply_column_cmaps(self) -> None:
        pass

    def _apply_column_text_cmaps(self) -> None:
        pass

    def autoset_fontcolors(
        self, fn: Callable = None, colnames: List[str] = None, **kwargs
    ) -> Table:
        """Sets the fontcolor of each table cell based on the facecolor of its rectangle patch.

        Args:
            fn (Callable, optional):
                Callable that takes the rectangle patches facecolor as
                rgba-value as argument.
                Defaults to plottable.font.contrasting_font_color if fn is None.
            colnames (List[str], optional):
                columns to apply the function to
            kwargs are passed to fn.

        Returns:
            plottable.table.Table
        """
        pass
