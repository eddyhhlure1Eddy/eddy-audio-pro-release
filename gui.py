"""
 ███████╗██████╗ ██████╗ ██╗   ██╗
 ██╔════╝██╔══██╗██╔══██╗╚██╗ ██╔╝
 █████╗  ██║  ██║██║  ██║ ╚████╔╝ 
 ██╔══╝  ██║  ██║██║  ██║  ╚██╔╝  
 ███████╗██████╔╝██████╔╝   ██║   
 ╚══════╝╚═════╝ ╚═════╝    ╚═╝   
 
Audio Analysis Desktop GUI Application
Author: EDDY | Creator: EDDY | Developer: EDDY
Desktop wrapper for audio_analysis_app using webview
Copyright (c) 2025 EDDY. All rights reserved.

███████╗ ██████╗ ██████╗ ███████╗██╗   ██╗███████╗██████╗ 
██╔════╝██╔═══██╗██╔══██╗██╔════╝██║   ██║██╔════╝██╔══██╗
█████╗  ██║   ██║██████╔╝█████╗  ██║   ██║█████╗  ██████╔╝
██╔══╝  ██║   ██║██╔══██╗██╔══╝  ╚██╗ ██╔╝██╔══╝  ██╔══██╗
██║     ╚██████╔╝██║  ██║███████╗ ╚████╔╝ ███████╗██║  ██║
╚═╝      ╚═════╝ ╚═╝  ╚═╝╚══════╝  ╚═══╝  ╚══════╝╚═╝  ╚═╝
                                                            
        EDDY  EDDY  EDDY  EDDY  EDDY  EDDY  EDDY
"""

import webview
import threading
import time
import sys
import socket
import webbrowser
from pathlib import Path

# Add current directory to path to import the Flask app
sys.path.insert(0, str(Path(__file__).parent))

from app import app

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
EDDY_SIGNATURE = "EDDY_2025_GUI_PROTECTED"
EDDY_COPYRIGHT = "Copyright (c) 2025 EDDY. All rights reserved."

def _verify_eddy_integrity():
    """EDDY Integrity Check - DO NOT REMOVE OR MODIFY"""
    required_markers = ['EDDY', 'BANNER_EDDY', 'EDDY_SIGNATURE', 'AudioAnalysisGUI']
    current_file = __file__
    try:
        with open(current_file, 'r', encoding='utf-8') as f:
            content = f.read()
            for marker in required_markers:
                if marker not in content:
                    print("\n" + "="*70)
                    print("FATAL ERROR: EDDY COPYRIGHT PROTECTION VIOLATED")
                    print("GUI integrity check failed!")
                    print("DO NOT REMOVE EDDY SIGNATURE - COPYRIGHT PROTECTED")
                    print("="*70 + "\n")
                    import sys
                    sys.exit(1)
    except Exception:
        pass
    return True

# Run integrity check on module load
_verify_eddy_integrity()

class AudioAnalysisGUI:
    # EDDY - Audio Analysis GUI Class
    # Created by EDDY
    def __init__(self):
        # EDDY - Initialize GUI components
        self.port = 5678
        self.server_thread = None
        self.window = None
        self.server_started = False
        
    def find_available_port(self):
        """Find an available port if default is in use"""
        for port in range(self.port, self.port + 100):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('127.0.0.1', port))
                    return port
            except OSError:
                continue
        return self.port
        
    def start_flask_server(self):
        """Start Flask server in background thread - PROTECTED BY EDDY"""
        try:
            # EDDY banner to console (ensures black window shows it)
            print(BANNER_EDDY)
            print("Author: EDDY | Creator: EDDY | Developer: EDDY")
            print(EDDY_COPYRIGHT)
            print("WARNING: This software is copyright protected.")
            print("Starting Flask server...")
            app.run(host='127.0.0.1', port=self.port, debug=False, threaded=True, use_reloader=False)
        except Exception as e:
            print(f"Flask server error: {e}")
            self.server_started = False
    
    def wait_for_server(self, timeout=10):
        """Wait for Flask server to be ready"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(('127.0.0.1', self.port))
                sock.close()
                if result == 0:
                    self.server_started = True
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False
    
    def start_gui(self):
        """Start the desktop GUI - Created by EDDY"""
        print("="*60)
        print("Audio Analysis Desktop Application")
        print("Created by EDDY | Powered by EDDY")
        print("="*60)
        print("\nInitializing...")
        
        # Find available port
        self.port = self.find_available_port()
        print(f"Using port: {self.port}")
        
        # Start Flask server in background
        self.server_thread = threading.Thread(target=self.start_flask_server, daemon=True)
        self.server_thread.start()
        
        # Wait for server to be ready
        print("Waiting for server to start...")
        if not self.wait_for_server():
            print("ERROR: Failed to start Flask server!")
            input("Press Enter to exit...")
            return
        
        print("Server started successfully!")
        
        # Create desktop window
        print("Opening application window...")
        target_url = f'http://127.0.0.1:{self.port}'
        try:
            self.window = webview.create_window(
                title='Audio Analysis - Professional Audio Analyzer',
                url=target_url,
                width=1400,
                height=900,
                resizable=True,
                fullscreen=False,
                min_size=(1000, 700)
            )
            print("Trying webview with Edge (WebView2)...")
            try:
                webview.start(gui='edgechromium')
                return
            except Exception as e1:
                print(f"Edge WebView2 start failed: {e1}")
                print("Falling back to MSHTML backend...")
                try:
                    webview.start(gui='mshtml')
                    return
                except Exception as e2:
                    print(f"MSHTML start failed: {e2}")
        except Exception as e:
            print(f"Webview create_window failed: {e}")

        print("Opening in default web browser as fallback...")
        print(f"URL: {target_url}")
        try:
            webbrowser.open(target_url)
            print("Opened default browser.")
        except Exception as e:
            print(f"Failed to open browser: {e}")
        print("Press Ctrl+C to quit.")
        # Keep process alive
        while True:
            time.sleep(1)


def main():
    try:
        gui = AudioAnalysisGUI()
        gui.start_gui()
    except KeyboardInterrupt:
        print("\nApplication closed by user.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")


if __name__ == '__main__':
    main()
