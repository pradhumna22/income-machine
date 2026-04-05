# tools/video_assembler.py
import os
import ffmpeg

class VideoAssembler:
    def assemble(self, audio_path: str, clip_paths: list[str],
                 output_path: str, title: str = "") -> str:
        """Concatenates clips, adds audio, exports to output_path."""
        if not clip_paths:
            raise ValueError("No clips provided")

        inputs = [ffmpeg.input(c) for c in clip_paths]
        # Concat video streams only (no audio from clips)
        concat_parts = []
        for i in inputs:
            concat_parts.extend([i.video])
        video = ffmpeg.concat(*concat_parts, v=1, a=0)
        audio = ffmpeg.input(audio_path).audio

        (
            ffmpeg
            .output(video, audio, output_path,
                    vcodec="libx264", acodec="aac",
                    shortest=1)
            .overwrite_output()
            .run(quiet=True)
        )
        return output_path
