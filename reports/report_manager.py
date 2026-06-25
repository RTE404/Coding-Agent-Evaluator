"""
ReportManager — generates all enabled report formats and saves them
under output/reports/<agent>_<date>/.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from config.settings import REPORTS_DIR
from core.models import AgentReport
from reports.base import ReportGenerator
from reports.terminal_report import TerminalReport
from reports.markdown_report import MarkdownReport
from reports.json_report import JsonReport
from utils.logger import logger


_FORMAT_MAP: dict[str, ReportGenerator] = {
    "terminal": TerminalReport(),
    "markdown": MarkdownReport(),
    "json":     JsonReport(),
}


class ReportManager:
    """
    Generates reports for all agents in the requested formats.

    Usage::

        manager = ReportManager(formats=["terminal", "markdown"])
        manager.generate_all(reports)
    """

    def __init__(
        self,
        formats: Optional[list[str]] = None,
        output_dir: Optional[Path] = None,
    ) -> None:
        self._formats = [f.lower() for f in (formats or ["terminal", "markdown", "json"])]
        self._output_dir = Path(output_dir) if output_dir else REPORTS_DIR
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def generate_all(self, reports: dict[str, AgentReport]) -> dict[str, dict[str, Path]]:
        """
        Generate reports for every agent.

        Returns
        ───────
        dict mapping agent_name → {format_name → saved_file_path}
        """
        saved: dict[str, dict[str, Path]] = {}
        datestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

        for agent, report in reports.items():
            agent_dir = self._output_dir / f"{agent}_{datestamp}"
            agent_dir.mkdir(parents=True, exist_ok=True)
            saved[agent] = {}

            for fmt in self._formats:
                generator = _FORMAT_MAP.get(fmt)
                if generator is None:
                    logger.warning("Unknown report format '%s'. Skipping.", fmt)
                    continue

                content = generator.generate(report)

                if fmt == "terminal":
                    # Always print terminal report to stdout as well
                    try:
                        print(content)
                    except UnicodeEncodeError:
                        import sys
                        # Fallback for Windows consoles with cp1252/cp437
                        encoding = sys.stdout.encoding or 'utf-8'
                        print(content.encode(encoding, errors='replace').decode(encoding))

                file_path = agent_dir / f"report.{generator.extension}"
                file_path.write_text(content, encoding="utf-8")
                saved[agent][fmt] = file_path
                logger.info(
                    "Report saved: %s/%s → %s",
                    agent, fmt, file_path,
                )

        return saved
