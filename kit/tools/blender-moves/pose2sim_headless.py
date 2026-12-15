"""Make a Pose2Sim project's Config.toml run in a cloud container with no screen (no tkinter, no Qt) and no access
to download.openmmlab.com: turns off every GUI and display, skips saving videos, and points pose estimation at the
Hugging Face copies of the same RTMPose/YOLOX models that Pose2Sim's own Config.toml lists.
Usage: python pose2sim_headless.py <project_dir>   then, in that folder:
  python -c "import matplotlib; matplotlib.use('Agg'); from Pose2Sim import Pose2Sim as P; \\
             P.poseEstimation(); P.synchronization(); P.personAssociation(); P.triangulation(); P.filtering()"
Calibration: put a Calib*.toml in <project>/calibration/ (triangulate_court.write_pose2sim_calib for court footage)
and skip Pose2Sim.calibration()."""
import re
import sys

HF = "https://huggingface.co/datasets/DavidPagnon/rtmlib_models/resolve/main/mmpose/rtmposev1/onnx_sdk/"
MODE = ('mode = """{\'det_class\':\'YOLOX\', \'det_model\':\'' + HF + 'yolox_m_8xb8-300e_humanart-c2c7a14a.onnx\', '
        '\'det_input_size\':[640, 640], \'pose_class\':\'RTMPose\', \'pose_model\':\'' + HF +
        'rtmpose-m_simcc-body7_pt-body7-halpe26_700e-256x192-4d3e73dd_20230605.onnx\', \'pose_input_size\':[192,256]}"""')

path = sys.argv[1].rstrip("/") + "/Config.toml"
s = open(path).read()
s = re.sub(r"(?m)^mode = '[a-z]+'", lambda m: MODE, s, count=1)
s = re.sub(r"(?m)^(\s*(?:display|show)_[a-z_]+) = true", r"\1 = false", s)
s = re.sub(r"(?m)^(\s*save_[a-z_]*plots) = true", r"\1 = false", s)  # plots pull in a Qt backend
s = re.sub(r"(?m)^(synchronization_gui|run_pose_editor) = true", r"\1 = false", s)
s = re.sub(r"(?m)^save_video = .*?(#|$)", r'save_video = "none" \1', s, count=1)
open(path, "w").write(s)
print("headless Config.toml written:", path)
