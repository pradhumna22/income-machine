# tools/video_assembler.py
import os
import ffmpeg

class VideoAssembler:
    def assemble(self, audio_path: str, clip_paths: list[str],
                 output_path: str, title: str = "") -> str:
        """Concatenates clips, adds audio, exports to output_path."""
        if not clip_paths:
            raise ValueError("No clips provided")

        # Build concat filter for video clips
        inputs = [ffmpeg.input(c) for c in clip_paths]
        video = ffmpeg.concat(*[i.video for i in inputs], v=1, a=0)
        audio = ffmpeg.input(audio_path).audio

        (
            ffmpeg
            .output(video, audio, output_path,
                    vcodec="libx264", acodec="aac",
                    shortest=None, **{"map": "0:v:0"})
            .overwrite_output()
            .run(quiet=True)
        )
        return output_path
