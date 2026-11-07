#!/usr/bin/env python3
"""Install / upgrade MusiK Golden Torus v2.2, including its live spectrum connection.

This installer does not touch any visualizers other than Golden Torus. It
backs up every overwritten/edited file and is safe to run more than once.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil


EFFECT_NAME = "Golden Torus"
NEW_FILES = ("golden_torus.py", "golden_torus_qt.py", "golden_torus_spectrum.py")


def backup_path(path: Path) -> Path:
	candidate = path.with_name(f"{path.name}.before_v2_2.bak")
	index = 1
	while candidate.exists():
		candidate = path.with_name(f"{path.name}.before_v2_2.{index}.bak")
		index += 1
	return candidate


def insert_once(text: str, anchor: str, insertion: str, *, already: str | None = None) -> str:
	if already is not None and already in text:
		return text
	if text.count(anchor) != 1:
		raise ValueError(f"Odotettua yksikäsitteistä kohtaa ei löytynyt tiedostosta: {anchor!r}")
	return text.replace(anchor, anchor + insertion, 1)


def patch_settings(text: str) -> str:
	match = re.search(r"(?ms)^EFFECTS\s*=\s*\((.*?)\)", text)
	if match is None:
		raise ValueError("musik/settings.py: EFFECTS-tuplaa ei löytynyt")
	content = match.group(1)
	if re.search(r"['\"]Golden Torus['\"]", content):
		return text
	content = content.rstrip()
	content += ("" if content.endswith(",") else ",") + '\n           "Golden Torus"'
	return text[:match.start(1)] + content + text[match.end(1):]


def patch_app(text: str) -> str:
	# Stock MusiK or already-installed v1/v1.1: no duplicated registrations.
	text = insert_once(
		text,
		"from .attractor_pack_qt import AttractorPackVisualizer\n",
		"from .golden_torus_qt import GoldenTorusVisualizer\n",
		already="from .golden_torus_qt import GoldenTorusVisualizer",
	)
	text = insert_once(
		text,
		"else Visualizer(self) if effect == 0",
		'else GoldenTorusVisualizer(self) if effect == EFFECTS.index("Golden Torus")\n                                ',
		already='GoldenTorusVisualizer(self) if effect == EFFECTS.index("Golden Torus")',
	)

	# on_spectrum(levels, max_frequency) is a new slot used only by this effect.
	# Connect and disconnect it as the rest of the audio signals are managed.
	disconnect = "self.analysis.bands.disconnect(visual.on_bands)"
	if "self.analysis.spectrum.disconnect(visual.on_spectrum)" not in text:
		if text.count(disconnect) != 1:
			raise ValueError("musik/app.py: äänisignaalin irrotuskohta ei ole yksikäsitteinen")
		m = re.search(r"(?m)^(?P<pad>[ \t]*)" + re.escape(disconnect) + r"[ \t]*$", text)
		if m is None:
			raise ValueError("musik/app.py: spektrin irrotuskohtaa ei löytynyt")
		padding = m.group("pad")
		replacement = m.group(0) + "\n" + padding + "if isinstance(visual, GoldenTorusVisualizer):\n" + padding + "    self.analysis.spectrum.disconnect(visual.on_spectrum)"
		text = text[:m.start()] + replacement + text[m.end():]

	connect = "self.analysis.bands.connect(self.visualizer.on_bands)"
	if "self.analysis.spectrum.connect(self.visualizer.on_spectrum)" not in text:
		if text.count(connect) != 1:
			raise ValueError("musik/app.py: äänisignaalin kytkentäkohta ei ole yksikäsitteinen")
		m = re.search(r"(?m)^(?P<pad>[ \t]*)" + re.escape(connect) + r"[ \t]*$", text)
		if m is None:
			raise ValueError("musik/app.py: spektrin kytkentäkohtaa ei löytynyt")
		padding = m.group("pad")
		replacement = m.group(0) + "\n" + padding + "if isinstance(self.visualizer, GoldenTorusVisualizer):\n" + padding + "    self.analysis.spectrum.connect(self.visualizer.on_spectrum)"
		text = text[:m.start()] + replacement + text[m.end():]
	return text


def install(repo: Path, source: Path) -> None:
	repo = repo.resolve()
	folder = repo / "musik"
	app = folder / "app.py"
	settings = folder / "settings.py"
	if not app.is_file() or not settings.is_file():
		raise ValueError("Käynnistä asennus MusiK-repon juuresta (musik/app.py ja musik/settings.py tarvitaan)")

	# Compute every change up front: invalid or changed project layouts fail
	# without any partial modifications.
	original_app = app.read_text(encoding="utf-8")
	original_settings = settings.read_text(encoding="utf-8")
	new_app = patch_app(original_app)
	new_settings = patch_settings(original_settings)
	updates = []
	for path, old, new in (
		(app, original_app.encode("utf-8"), new_app.encode("utf-8")),
		(settings, original_settings.encode("utf-8"), new_settings.encode("utf-8")),
	):
		if old != new:
			updates.append((path, new))

	for filename in NEW_FILES:
		source_file = source / filename
		if not source_file.is_file():
			raise FileNotFoundError(f"Asennuspaketista puuttuu {filename}")
		target = folder / filename
		new = source_file.read_bytes()
		if target.exists():
			old = target.read_bytes()
			if old == new:
				continue
			# Protect unrelated user files with conflicting names.
			if (filename == "golden_torus.py" and b"class GoldenTorusRenderer" not in old) or (
				filename == "golden_torus_qt.py" and b"class GoldenTorusVisualizer" not in old
			) or (filename == "golden_torus_spectrum.py" and b"def ring_profile(" not in old):
				raise ValueError(f"{target} ei vaikuta aiemmalta Golden Torukselta, ei ylikirjoiteta")
		updates.append((target, new))

	if not updates:
		print("Golden Torus v2.2 on jo asennettu; ei muutoksia.")
		return

	for target, new in updates:
		if target.exists():
			backup = backup_path(target)
			shutil.copy2(target, backup)
			print(f"Varmuuskopio: {backup.relative_to(repo)}")
		target.write_bytes(new)
		print(f"Päivitetty: {target.relative_to(repo)}")
	print("Golden Torus v2.2 asennettu. Käynnistä MusiK uudelleen: uv run musik.py")


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--repo", type=Path, default=Path("."), help="MusiK-repon juurihakemisto")
	args = parser.parse_args()
	install(args.repo, Path(__file__).resolve().parent)
