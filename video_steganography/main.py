# main.py
import argparse, os
from extract_frames import extract_frames
from encode_frames import encode_message
from decode_frames import decode_message
from reconstruct_video import reconstruct_video

def ensure_dirs():
    os.makedirs("input_video", exist_ok=True)
    os.makedirs("output/extracted_frames", exist_ok=True)
    os.makedirs("output/encoded_frames", exist_ok=True)

def main():
    ensure_dirs()
    parser = argparse.ArgumentParser(description="Video Steganography (LSB + OpenCV)")
    sub = parser.add_subparsers(dest="mode", required=True)

    p1 = sub.add_parser("extract")
    p1.add_argument("--video", default="input_video/input_video.mp4")
    p1.add_argument("--out_dir", default="output/extracted_frames")

    p2 = sub.add_parser("encode")
    p2.add_argument("--video", default="input_video/input_video.mp4")
    p2.add_argument("--secret", default="secret.txt")
    p2.add_argument("--out_dir", default="output/encoded_frames")
    p2.add_argument("--pattern", choices=["all", "odd", "even", "fibonacci"], default="fibonacci")

    p3 = sub.add_parser("decode")
    p3.add_argument("--frames_dir", default="output/encoded_frames")
    p3.add_argument("--pattern", choices=["all", "odd", "even", "fibonacci"], default="fibonacci")
    p3.add_argument("--out", default="output/recovered_secret.txt")

    p4 = sub.add_parser("reconstruct")
    p4.add_argument("--frames_dir", default="output/encoded_frames")
    p4.add_argument("--out_video", default="output/encoded_output.avi")
    p4.add_argument("--fps", type=int, default=25)

    args = parser.parse_args()

    if args.mode == "extract":
        extract_frames(args.video, args.out_dir)
    elif args.mode == "encode":
        frames, _ = extract_frames(args.video, "output/extracted_frames")
        encode_message(frames, args.secret, args.out_dir, args.pattern)
    elif args.mode == "decode":
        decode_message(args.frames_dir, args.pattern, args.out)
    elif args.mode == "reconstruct":
        reconstruct_video(args.frames_dir, args.out_video, args.fps)

if __name__ == "__main__":
    main()