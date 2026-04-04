# tests/test_video_assembler.py
import pytest
from unittest.mock import patch, MagicMock
from tools.video_assembler import VideoAssembler

def test_assemble_returns_output_path(tmp_path):
    assembler = VideoAssembler()
    audio = tmp_path / "audio.mp3"
    audio.write_bytes(b"fake audio")
    clips = [str(tmp_path / "clip1.mp4")]

    with patch('tools.video_assembler.ffmpeg') as mock_ff:
        mock_ff.input.return_value = MagicMock()
        mock_ff.concat.return_value = MagicMock()
        mock_ff.output.return_value = MagicMock()
        mock_ff.run = MagicMock()
        out = assembler.assemble(
            audio_path=str(audio),
            clip_paths=clips,
            output_path=str(tmp_path / "final.mp4"),
            title="Test Video"
        )
    assert out == str(tmp_path / "final.mp4")
