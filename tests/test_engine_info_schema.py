"""Engine Info schema browser helpers (pure functions, no Flet render)."""

from __future__ import annotations

from core.engine_probe import probe
from screens.engine_info_screen import catalog_entries, option_rows


def test_catalog_entries_cover_schema_sets_exactly():
    info = probe()
    assert {title for title, _ in catalog_entries(info, "encoders")} == set(info.encoders)
    assert {title for title, _ in catalog_entries(info, "decoders")} == set(info.decoders)
    assert {title for title, _ in catalog_entries(info, "filters")} == set(info.filters)
    assert {title for title, _ in catalog_entries(info, "formats")} == set(info.formats)
    assert {title for title, _ in catalog_entries(info, "bitstream")} == set(info.bitstream_filters)

    streams = catalog_entries(info, "streams")
    stream_titles = {title for title, _ in streams}
    for name in info.disposition_names:
        assert f"disposition.{name}" in stream_titles
    for name in info.side_data_types:
        assert f"side_data.{name}" in stream_titles
    for name in info.pixel_formats:
        assert f"pix_fmt.{name}" in stream_titles
    for name in info.sample_formats:
        assert f"sample_fmt.{name}" in stream_titles

    runtime = catalog_entries(info, "runtime")
    runtime_titles = {title for title, _ in runtime}
    for name in info.error_types:
        assert f"error_type.{name}" in runtime_titles
    for name in info.error_classes:
        assert f"error.{name}" in runtime_titles
    for name in info.log_levels:
        assert f"loglevel.{name}" in runtime_titles


def test_catalog_filter_matches_title_and_detail():
    info = probe()
    filtered = catalog_entries(info, "filters", "scale")
    titles = {title for title, _ in filtered}
    assert "scale" in titles
    assert all("scale" in title.lower() or "scale" in detail.lower() for title, detail in filtered)
    assert catalog_entries(info, "filters", "definitely-no-such-filter-xyz") == []
    # Format details carry input/output flags + extensions from the wheel.
    fmt_rows = dict(catalog_entries(info, "formats"))
    assert "in" in fmt_rows.get("matroska", "")


def test_option_rows_render_measured_codec_schema():
    info = probe()
    codec = sorted(info.encoder_option_schema)[0]
    schema = info.options_for(codec, "w")
    rows = option_rows(info, codec, "w")
    assert [name for name, _ in rows] == [entry["name"] for entry in schema]
    assert all(detail for _name, detail in rows)
    assert option_rows(info, "definitely-not-a-codec", "w") == []
    decoder = sorted(info.decoder_option_schema)[0]
    assert option_rows(info, decoder, "r")
