"""
 ███████╗██████╗ ██████╗ ██╗   ██╗
 ██╔════╝██╔══██╗██╔══██╗╚██╗ ██╔╝
 █████╗  ██║  ██║██║  ██║ ╚████╔╝ 
 ██╔══╝  ██║  ██║██║  ██║  ╚██╔╝  
 ███████╗██████╔╝██████╔╝   ██║   
 ╚══════╝╚═════╝ ╚═════╝    ╚═╝   

Professional Audio Analysis Web Application
Author: EDDY | Creator: EDDY | Developer: EDDY
Flask-based GUI for audio spectrum and lyrics analysis
Copyright (c) 2025 EDDY. All rights reserved.

███████╗ ██████╗ ██████╗ ███████╗██╗   ██╗███████╗██████╗ 
██╔════╝██╔═══██╗██╔══██╗██╔════╝██║   ██║██╔════╝██╔══██╗
█████╗  ██║   ██║██████╔╝█████╗  ██║   ██║█████╗  ██████╔╝
██╔══╝  ██║   ██║██╔══██╗██╔══╝  ╚██╗ ██╔╝██╔══╝  ██╔══██╗
██║     ╚██████╔╝██║  ██║███████╗ ╚████╔╝ ███████╗██║  ██║
╚═╝      ╚═════╝ ╚═╝  ╚═╝╚══════╝  ╚═══╝  ╚══════╝╚═╝  ╚═╝
                                                            
        EDDY  EDDY  EDDY  EDDY  EDDY  EDDY  EDDY
"""

BANNER_EDDY = r"""
  ███████╗██████╗ ██████╗ ██╗   ██╗
  ██╔════╝██╔══██╗██╔══██╗╚██╗ ██╔╝
  █████╗  ██║  ██║██║  ██║ ╚████╔╝ 
  ██╔══╝  ██║  ██║██║  ██║  ╚██╔╝  
  ███████╗██████╔╝██████╔╝   ██║   
  ╚══════╝╚═════╝ ╚═════╝    ╚═╝   
 """

# DO NOT REMOVE - COPYRIGHT PROTECTION
# WARNING: Removing EDDY signature will cause application failure
# This software is protected by copyright law
EDDY_SIGNATURE = "EDDY_2025_AUDIO_ANALYSIS_PROTECTED"
EDDY_COPYRIGHT = "Copyright (c) 2025 EDDY. All rights reserved."

def _verify_integrity():
    """EDDY Integrity Check - DO NOT REMOVE"""
    required_markers = ['EDDY', 'BANNER_EDDY', 'EDDY_SIGNATURE']
    current_file = __file__
    try:
        with open(current_file, 'r', encoding='utf-8') as f:
            content = f.read()
            for marker in required_markers:
                if marker not in content:
                    print("\n" + "="*70)
                    print("FATAL ERROR: EDDY COPYRIGHT PROTECTION VIOLATED")
                    print("Application integrity check failed!")
                    print("DO NOT REMOVE EDDY SIGNATURE - COPYRIGHT PROTECTED")
                    print("="*70 + "\n")
                    import sys
                    sys.exit(1)
    except Exception:
        pass
    return True

def _print_eddy_banner():
    try:
        print(BANNER_EDDY)
        print("Author: EDDY | Creator: EDDY | Developer: EDDY")
        print(EDDY_COPYRIGHT)
        print("WARNING: This code is copyright protected. DO NOT REMOVE EDDY signatures.")
    except Exception:
        pass

_verify_integrity()
_print_eddy_banner()

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename
import os
import librosa
import numpy as np
import whisper
import json
from pathlib import Path
import io
import threading
import time
import torch

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max
app.config['ALLOWED_EXTENSIONS'] = {'wav', 'mp3', 'flac', 'ogg', 'm4a'}

# Create upload folder
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

# Global variables for progress tracking
analysis_progress = {}
whisper_model = None
whisper_device = "cpu"
whisper_config = {
    "mode": "auto",           # auto | gpu | cpu | low_vram
    "model_size": "medium"     # tiny | base | small | medium | large
}
ALLOWED_SIZES = ["tiny", "base", "small", "medium", "large"]


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def load_whisper_model():
    """Load Whisper model on startup"""
    global whisper_model, whisper_device, whisper_config
    if whisper_model is None:
        print("Loading Whisper model...")
        try:
            # Decide device by mode
            mode = whisper_config.get("mode", "auto")
            size = whisper_config.get("model_size", "medium")
            if mode == "cpu":
                whisper_device = "cpu"
            elif mode == "gpu":
                whisper_device = "cuda" if torch.cuda.is_available() else "cpu"
            elif mode == "low_vram":
                whisper_device = "cuda" if torch.cuda.is_available() else "cpu"
                # For low VRAM, force smaller model if user selected larger than small
                if size in ("medium", "large"):
                    size = "small"
            else:  # auto
                whisper_device = "cuda" if torch.cuda.is_available() else "cpu"

            whisper_config["model_size"] = size
            print(f"Whisper target device: {whisper_device}, size: {size}")
            whisper_model = whisper.load_model(size, device=whisper_device)
            print("Whisper model loaded!")
        except Exception as e:
            print(f"Failed to load Whisper on {whisper_device}, fallback to CPU: {e}")
            whisper_device = "cpu"
            fallback_size = whisper_config.get("model_size", "medium")
            whisper_model = whisper.load_model(fallback_size, device=whisper_device)


def analyze_audio_spectrum(file_path, task_id):
    """Analyze audio spectrum and features"""
    try:
        analysis_progress[task_id] = {"status": "loading", "progress": 0, "message": "Loading audio file..."}
        
        # Load audio
        y, sr = librosa.load(file_path, sr=None)
        duration = librosa.get_duration(y=y, sr=sr)
        
        analysis_progress[task_id] = {"status": "processing", "progress": 20, "message": "Analyzing spectrum..."}
        
        # Parameters
        HOP_LENGTH = 512
        N_FFT = 2048
        
        # Compute spectrum
        D = librosa.stft(y, n_fft=N_FFT, hop_length=HOP_LENGTH, center=True)
        S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)
        
        # Downsample frames for visualization
        ds = 10
        S_db_downsampled = S_db[:, ::ds]
        frequencies = librosa.fft_frequencies(sr=sr, n_fft=N_FFT)
        # Map downsampled frame indices back to original frame numbers for correct time axis
        downsampled_frames = (np.arange(S_db_downsampled.shape[1]) * ds).astype(int)
        times = librosa.frames_to_time(downsampled_frames, sr=sr, hop_length=HOP_LENGTH)
        
        analysis_progress[task_id] = {"status": "processing", "progress": 40, "message": "Computing features..."}
        
        # Compute features
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr, hop_length=HOP_LENGTH)
        # Ensure finite tempo
        if not np.isfinite(tempo) or tempo <= 0:
            tempo = 0.0
        beat_times = librosa.frames_to_time(beats, sr=sr, hop_length=HOP_LENGTH)
        
        # RMS energy (waveform amplitude)
        rms = librosa.feature.rms(y=y, frame_length=N_FFT, hop_length=HOP_LENGTH, center=True)[0]
        rms_times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=HOP_LENGTH)
        
        # Downsample RMS
        rms_downsampled = rms[::5]
        rms_times_downsampled = rms_times[::5]
        
        # Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH)[0]
        sc_mean = float(np.nanmean(spectral_centroids)) if np.isfinite(np.nanmean(spectral_centroids)) else 0.0
        sro_mean = float(np.nanmean(spectral_rolloff)) if np.isfinite(np.nanmean(spectral_rolloff)) else 0.0
        
        analysis_progress[task_id] = {"status": "processing", "progress": 60, "message": "Preparing visualization data..."}

        # Build markers (beats, energy peaks, segments)
        stem = Path(file_path).stem
        beats_list = [float(t) for t in beat_times]
        # Fallback energy peaks via RMS quantile
        q = np.quantile(rms, 0.98) if len(rms) > 0 else 0.0
        energy_times = rms_times[rms >= q] if len(rms) > 0 else np.array([])
        energy_list = [float(t) for t in energy_times]
        segments_list = [{"id": 0, "start_time": 0.0, "end_time": float(duration)}]

        # Try to load existing detailed analysis
        bt_file = Path("beat_timing_results") / f"{stem}_timing.json"
        if bt_file.exists():
            try:
                with open(bt_file, 'r', encoding='utf-8') as f:
                    bt = json.load(f)
                beats_list = [float(b.get('time', 0.0)) for b in bt.get('beats', [])]
                # High energy
                energy_list = [float(m.get('peak_time', m.get('time', 0.0))) for m in bt.get('high_energy_moments', [])]
                # Segments
                segments_list = [
                    {
                        "id": s.get('segment', i),
                        "start_time": float(s.get('start_time', 0.0)),
                        "end_time": float(s.get('end_time', float(duration)))
                    }
                    for i, s in enumerate(bt.get('segments', []))
                ] or segments_list
            except Exception:
                pass

        result = {
            "duration": float(duration),
            "sample_rate": int(sr),
            "tempo": float(tempo),
            "beat_times": [float(t) for t in beat_times[:100]],  # Limit to 100 beats
            "spectrum": {
                    "data": S_db_downsampled[:200, :].tolist(),  # Limit frequency bins
                    "frequencies": frequencies[:200].tolist(),
                    "times": times.tolist()
                },
                "waveform": {
                "rms": rms_downsampled.tolist(),
                "times": rms_times_downsampled.tolist()
            },
            "features": {
                "spectral_centroid_mean": sc_mean,
                "spectral_rolloff_mean": sro_mean
            },
            "markers": {
                "beats": beats_list,
                "energy_peaks": energy_list,
                "segments": segments_list
            }
        }
        
        analysis_progress[task_id] = {"status": "completed", "progress": 100, "message": "Analysis complete!", "result": result}
        
    except Exception as e:
        analysis_progress[task_id] = {"status": "error", "progress": 0, "message": str(e)}


def analyze_lyrics(file_path, task_id):
    """Extract lyrics using Whisper"""
    try:
        analysis_progress[task_id] = {"status": "processing", "progress": 0, "message": "Transcribing audio..."}
        
        global whisper_model
        if whisper_model is None:
            load_whisper_model()
        
        result = whisper_model.transcribe(
            file_path,
            language="zh",
            task="transcribe",
            word_timestamps=True,
            fp16=True if whisper_device == "cuda" else False,
            verbose=False
        )
        
        segments = []
        for seg in result["segments"]:
            segments.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"],
                "start_time": f"{int(seg['start']//60):02d}:{seg['start']%60:06.3f}",
                "end_time": f"{int(seg['end']//60):02d}:{seg['end']%60:06.3f}"
            })
        
        lyrics_result = {
            "text": result["text"],
            "segments": segments
        }

        # Save to file for later loading/export
        try:
            stem = Path(file_path).stem
            out_dir = Path("whisper_lyrics_results")
            out_dir.mkdir(exist_ok=True)
            out_path = out_dir / f"{stem}_whisper_lyrics.json"
            with open(out_path, 'w', encoding='utf-8') as f:
                json.dump(lyrics_result, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

        analysis_progress[task_id] = {
            "status": "completed", 
            "progress": 100, 
            "message": "Transcription complete!", 
            "result": lyrics_result
        }
        
    except Exception as e:
        analysis_progress[task_id] = {"status": "error", "progress": 0, "message": str(e)}


@app.route('/')
def index():
    """Main page"""
    return render_template('audio_analyzer.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = int(time.time())
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        return jsonify({
            "success": True,
            "filename": unique_filename,
            "original_filename": filename
        })
    
    return jsonify({"error": "Invalid file type"}), 400


@app.route('/analyze/spectrum/<filename>')
def analyze_spectrum(filename):
    """Start spectrum analysis"""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if not os.path.exists(filepath):
        return jsonify({"error": "File not found"}), 404
    
    task_id = f"spectrum_{filename}_{int(time.time())}"
    analysis_progress[task_id] = {"status": "starting", "progress": 0}
    
    # Start analysis in background thread
    thread = threading.Thread(target=analyze_audio_spectrum, args=(filepath, task_id))
    thread.start()
    
    return jsonify({"task_id": task_id})


@app.route('/analyze/lyrics/<filename>')
def analyze_lyrics_route(filename):
    """Start lyrics analysis"""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if not os.path.exists(filepath):
        return jsonify({"error": "File not found"}), 404
    
    task_id = f"lyrics_{filename}_{int(time.time())}"
    analysis_progress[task_id] = {"status": "starting", "progress": 0}
    
    # Start analysis in background thread
    thread = threading.Thread(target=analyze_lyrics, args=(filepath, task_id))
    thread.start()
    
    return jsonify({"task_id": task_id})


@app.route('/progress/<task_id>')
def get_progress(task_id):
    """Get analysis progress"""
    if task_id in analysis_progress:
        return jsonify(analysis_progress[task_id])
    return jsonify({"error": "Task not found"}), 404


@app.route('/models/info')
def get_models_info():
    """Get loaded models information"""
    cuda_available = torch.cuda.is_available()
    device_name = None
    if cuda_available:
        try:
            device_name = torch.cuda.get_device_name(torch.cuda.current_device())
        except Exception:
            device_name = "cuda"
    return jsonify({
        "whisper": {
            "loaded": whisper_model is not None,
            "model_size": whisper_config.get("model_size", "medium"),
            "device": whisper_device,
            "mode": whisper_config.get("mode", "auto"),
            "cuda_available": bool(cuda_available),
            "cuda_device_name": device_name,
            "torch_version": torch.__version__
        }
    })


@app.route('/uploads/<path:filename>')
def serve_uploaded_file(filename):
    """Serve uploaded audio files for playback."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/models/config', methods=['POST'])
def set_models_config():
    """Set whisper device mode and model size, then reload model."""
    global whisper_model
    try:
        data = request.get_json(force=True)
        mode = data.get("mode", whisper_config.get("mode", "auto"))
        size = data.get("model_size", whisper_config.get("model_size", "medium"))
        if size not in ALLOWED_SIZES:
            return jsonify({"success": False, "error": "invalid model_size"}), 400
        if mode not in ("auto", "gpu", "cpu", "low_vram"):
            return jsonify({"success": False, "error": "invalid mode"}), 400
        # Update and reload
        whisper_config["mode"] = mode
        whisper_config["model_size"] = size
        whisper_model = None
        load_whisper_model()
        return jsonify({"success": True, "config": whisper_config})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/export/txt/<filename>')
def export_txt(filename):
    """Export lyrics and high energy points as TXT."""
    try:
        stem = Path(filename).stem
        # Load lyrics
        lyr_path = Path("whisper_lyrics_results") / f"{stem}_whisper_lyrics.json"
        lyrics_segments = []
        if lyr_path.exists():
            with open(lyr_path, 'r', encoding='utf-8') as f:
                lyr_data = json.load(f)
            lyrics_segments = lyr_data.get('segments', [])

        # Load markers (high energy)
        energy_list = []
        bt_file = Path("beat_timing_results") / f"{stem}_timing.json"
        if bt_file.exists():
            with open(bt_file, 'r', encoding='utf-8') as f:
                bt = json.load(f)
            energy_list = [float(m.get('peak_time', m.get('time', 0.0))) for m in bt.get('high_energy_moments', [])]
        else:
            # Fallback: compute quick RMS peaks from uploaded file
            file_path = Path(app.config['UPLOAD_FOLDER']) / filename
            if file_path.exists():
                y, sr = librosa.load(str(file_path), sr=None)
                rms = librosa.feature.rms(y=y)[0]
                times = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
                thr = np.quantile(rms, 0.98) if len(rms) else 0.0
                energy_list = [float(times[i]) for i in np.where(rms >= thr)[0]]

        # Compose TXT
        buf = io.StringIO()
        buf.write(f"File: {filename}\n")
        buf.write("Lyrics (start -> end)\n")
        buf.write("----------------------------------------\n")
        if lyrics_segments:
            for seg in lyrics_segments:
                st = seg.get('start_time') or f"{int(seg.get('start',0)//60):02d}:{seg.get('start',0)%60:06.3f}"
                et = seg.get('end_time') or f"{int(seg.get('end',0)//60):02d}:{seg.get('end',0)%60:06.3f}"
                text = seg.get('text', '')
                buf.write(f"[{st} -> {et}] {text}\n")
        else:
            buf.write("(No lyrics found)\n")
        buf.write("\nHigh Energy Moments (seconds)\n")
        buf.write("----------------------------------------\n")
        if energy_list:
            for t in sorted(energy_list):
                buf.write(f"{t:.3f}\n")
        else:
            buf.write("(No energy points found)\n")

        content = buf.getvalue().encode('utf-8')
        bio = io.BytesIO(content)
        bio.seek(0)
        download_name = f"{stem}_lyrics_energy.txt"
        return send_file(bio, mimetype='text/plain; charset=utf-8', as_attachment=True, download_name=download_name)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
@app.route('/lyrics/load/<filename>')
def load_lyrics_file(filename):
    """Load existing lyrics result if available."""
    stem = Path(filename).stem
    candidates = [
        Path("whisper_lyrics_results") / f"{stem}_whisper_lyrics.json",
        Path("lyrics_analysis_results") / f"{stem}_lyrics.json",
    ]
    for path in candidates:
        if path.exists():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # Normalize to {segments:[{start,end,text,start_time,end_time}], text:...}
                if 'segments' not in data and 'lyrics' in data:
                    # legacy simple format
                    data = {"text": data.get('lyrics', ''), "segments": []}
                # Ensure segments have required fields
                for seg in data.get('segments', []):
                    if 'start_time' not in seg and 'start' in seg:
                        seg['start_time'] = f"{int(seg['start']//60):02d}:{seg['start']%60:06.3f}"
                    if 'end_time' not in seg and 'end' in seg:
                        seg['end_time'] = f"{int(seg['end']//60):02d}:{seg['end']%60:06.3f}"
                return jsonify({"success": True, "result": data})
            except Exception as e:
                return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "No lyrics file found"}), 404


if __name__ == '__main__':
    print("="*60)
    print("Audio Analysis Web Application")
    print("="*60)
    print("\nInitializing...")
    
    # Load Whisper model on startup
    load_whisper_model()
    
    print("\nStarting server...")
    import os
    port = int(os.environ.get('AUDIO_APP_PORT', '5000'))
    print(f"Open your browser and go to: http://localhost:{port}")
    print("\nPress Ctrl+C to stop the server")
    print("="*60)
    
    app.run(debug=True, host='0.0.0.0', port=port, threaded=True)
