"""Full runtime av-schema tests: every catalog comes from the installed wheel."""

from __future__ import annotations

import typing

import av
import av.filter
import av.packet
import av.sidedata.sidedata as av_sidedata

from core import engine_probe
from core.engine_probe import probe


def test_codec_types_and_modes_match_live_av():
    p = probe()
    assert set(p.codec_modes) == p.codecs
    for name, modes in p.codec_modes.items():
        assert set(modes) <= {"r", "w"} and modes
        for mode in modes:
            av.codec.Codec(name, mode=mode)
        assert p.codec_types[name] in {
            "video",
            "audio",
            "subtitle",
            "data",
            "attachment",
            "other",
            "",
        }


def test_decoder_schema_covers_decoders_and_has_codecoption_shape():
    p = probe()
    assert set(p.decoder_options) == p.decoders
    assert set(p.decoder_option_schema) <= p.decoders
    assert p.decoder_option_schema, "expected at least some decoder option schemas"
    for codec, schema in p.decoder_option_schema.items():
        assert schema, codec
        names = set(p.decoder_options[codec])
        for row in schema:
            assert row["name"]
            assert set(row) >= {
                "name",
                "type",
                "choices",
                "default",
                "min",
                "max",
                "help",
                "is_array",
            }
            assert row["name"] in names
    # Spot-check a real decoder context: schema must equal av's live options.
    codec_name = sorted(p.decoder_option_schema)[0]
    ctx = av.CodecContext.create(codec_name, "r")
    live = list(ctx.supported_options.generic) + list(ctx.supported_options.private)
    assert {o["name"] for o in p.decoder_option_schema[codec_name]} == {str(o.name) for o in live}
    assert p.options_for(codec_name, "r") == p.decoder_option_schema[codec_name]
    assert p.options_for("not-a-codec", "r") == []


def test_filter_metadata_matches_live_filter_objects():
    p = probe()
    assert set(p.filter_meta) == p.filters
    for name in sorted(p.filters):
        meta = p.filter_meta[name]
        live = av.filter.Filter(name)
        assert meta["description"] == str(live.description or "")
        assert meta["flags"] == int(live.flags or 0)
        assert [pad["name"] for pad in meta["inputs"]] == [pad.name for pad in live.inputs]
        assert [pad["type"] for pad in meta["outputs"]] == [pad.type for pad in live.outputs]
    assert p.filter_info("scale")["description"] == str(av.filter.Filter("scale").description or "")
    assert p.filter_info("not-a-filter") == {}


def test_runtime_enums_and_catalogs_come_from_av():
    p = probe()
    assert p.disposition_names == [m.name for m in av.stream.Disposition]
    assert p.disposition_values == {m.name: int(m.value) for m in av.stream.Disposition}
    assert p.side_data_types == [m.name for m in av_sidedata.Type]
    assert p.side_data_values == {m.name: int(m.value) for m in av_sidedata.Type}
    assert p.packet_side_data_types == sorted(
        str(x) for x in typing.get_args(av.packet.PktSideDataT)
    )
    import av.video.format as vf

    assert p.pixel_formats == sorted(str(name) for name in vf.names)
    assert p.error_types == [m.name for m in av.error.ErrorType]
    assert "FFmpegError" in p.error_classes
    assert "InvalidDataError" in p.error_classes
    assert p.log_levels["WARNING"] == int(av.logging.WARNING)
    assert "s16" in p.sample_formats or "fltp" in p.sample_formats


def test_enum_catalogs_round_trip_through_cache(tmp_path, monkeypatch):
    p = probe()
    cache = tmp_path / "probe.json"
    monkeypatch.setattr(engine_probe, "_probe_cache_path", lambda: cache)
    engine_probe._save_cached(p)
    loaded = engine_probe._load_cached()
    assert loaded is not None
    assert loaded.disposition_names == p.disposition_names
    assert loaded.disposition_values == p.disposition_values
    assert loaded.side_data_types == p.side_data_types
    assert loaded.packet_side_data_types == p.packet_side_data_types
    assert loaded.pixel_formats == p.pixel_formats
    assert loaded.sample_formats == p.sample_formats
    assert loaded.error_types == p.error_types
    assert loaded.error_classes == p.error_classes
    assert loaded.log_levels == p.log_levels
    assert loaded.codec_types == p.codec_types
    assert loaded.codec_modes == p.codec_modes
    assert loaded.filter_meta == p.filter_meta
    assert loaded.decoder_option_schema == p.decoder_option_schema
    assert loaded.decoder_options == p.decoder_options
    assert loaded.encoders == p.encoders
    assert loaded.filters == p.filters


def test_probe_cache_version_is_current():
    name = engine_probe._probe_cache_path().name
    assert "caps7" in name
    assert "caps3" not in name


def test_probe_remains_reasonably_fast():
    # Warm cache is instantaneous; this guards against accidental O(N^2) scans.
    import time

    start = time.perf_counter()
    assert probe().encoders
    assert time.perf_counter() - start < 2.0
