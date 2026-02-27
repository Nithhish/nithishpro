#!/usr/bin/env python3
"""
Keypoint Data Analysis Utility
Load and analyze skeleton keypoints from JSON files
"""
import json
import os
import glob
from pathlib import Path

class KeypointData:
    """Handle loading and analyzing keypoint JSON files"""
    
    def __init__(self, keypoints_dir="keypoints_json"):
        self.keypoints_dir = keypoints_dir
        self.frames = []
        self.frame_count = 0
    
    def load_frame(self, frame_num):
        """Load keypoints for a specific frame"""
        json_file = os.path.join(self.keypoints_dir, f"frame_{frame_num:06d}.json")
        if os.path.exists(json_file):
            with open(json_file, 'r') as f:
                return json.load(f)
        return None
    
    def load_all_frames(self):
        """Load all keypoint files"""
        json_files = sorted(glob.glob(os.path.join(self.keypoints_dir, "frame_*.json")))
        for json_file in json_files:
            with open(json_file, 'r') as f:
                self.frames.append(json.load(f))
        self.frame_count = len(self.frames)
        return self.frame_count
    
    def get_keypoint(self, frame_num, keypoint_num):
        """Get specific keypoint from frame"""
        frame_data = self.load_frame(frame_num)
        if frame_data and keypoint_num < len(frame_data['keypoints']):
            return frame_data['keypoints'][keypoint_num]
        return None
    
    def get_joints(self, frame_num):
        """Get named joints from frame"""
        JOINT_NAMES = [
            "nose", "left_eye", "right_eye", "left_ear", "right_ear",
            "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
            "left_wrist", "right_wrist", "left_hip", "right_hip",
            "left_knee", "right_knee", "left_ankle", "right_ankle",
            "neck", "head", "torso", "pelvis",
            "left_foot", "right_foot", "left_hand", "right_hand",
            "left_forearm", "right_forearm", "left_thigh", "right_thigh",
            "left_leg", "right_leg", "spine", "center"
        ]
        frame_data = self.load_frame(frame_num)
        if frame_data:
            joints = {}
            for i, name in enumerate(JOINT_NAMES[:len(frame_data['keypoints'])]):
                joints[name] = frame_data['keypoints'][i]
            return joints
        return None
    
    def export_as_csv(self, output_file="keypoints.csv"):
        """Export all keypoints to CSV format"""
        if not self.frames:
            self.load_all_frames()
        
        with open(output_file, 'w') as f:
            # Header
            header = "frame,timestamp,"
            kp_cols = []
            for i in range(33):
                kp_cols.append(f"kp{i}_x,kp{i}_y,kp{i}_z,kp{i}_vis")
            header += ",".join(kp_cols)
            f.write(header + "\n")
            
            # Data rows
            for frame_data in self.frames:
                row = f"{frame_data['frame']},{frame_data['timestamp']},"
                kp_vals = []
                for kp in frame_data['keypoints']:
                    kp_vals.append(f"{kp['x']},{kp['y']},{kp['z']},{kp['visibility']}")
                row += ",".join(kp_vals)
                f.write(row + "\n")
        
        print(f"[OK] Exported {len(self.frames)} frames to {output_file}")
    
    def get_frame_range(self, start, end):
        """Get keypoints for range of frames"""
        frames_data = []
        for i in range(start, min(end, self.frame_count)):
            frame_data = self.load_frame(i)
            if frame_data:
                frames_data.append(frame_data)
        return frames_data
    
    def calculate_distance(self, frame_num, kp1, kp2):
        """Calculate distance between two keypoints"""
        frame_data = self.load_frame(frame_num)
        if frame_data:
            p1 = frame_data['keypoints'][kp1]
            p2 = frame_data['keypoints'][kp2]
            
            dx = p2['x'] - p1['x']
            dy = p2['y'] - p1['y']
            dz = p2['z'] - p1['z']
            
            distance = (dx**2 + dy**2 + dz**2) ** 0.5
            return distance
        return None

# Example usage
if __name__ == "__main__":
    print("[INFO] Keypoint Data Analysis Utility")
    print("-" * 60)
    
    kp_data = KeypointData()
    
    # Check available frames
    json_files = glob.glob(os.path.join("keypoints_json", "frame_*.json"))
    total_frames = len(json_files)
    
    print(f"[INFO] Found {total_frames} JSON files")
    
    if total_frames > 0:
        # Load first frame
        first_frame = kp_data.load_frame(0)
        if first_frame:
            print(f"[OK] Loaded frame 0:")
            print(f"     Frame: {first_frame['frame']}")
            print(f"     Timestamp: {first_frame['timestamp']}")
            print(f"     Keypoints: {first_frame['total_keypoints']}")
            print(f"     First keypoint (nose): {first_frame['keypoints'][0]}")
        
        # Export statistics
        print("\n[INFO] Loading all frames for analysis...")
        count = kp_data.load_all_frames()
        print(f"[OK] Loaded {count} frames")
        
        # Export to CSV
        print("\n[INFO] Exporting to CSV...")
        kp_data.export_as_csv("keypoints_export.csv")
        
        # Calculate some distances
        print("\n[INFO] Sample distance calculations (Frame 0):")
        if total_frames > 0:
            # Distance left elbow to left wrist
            dist = kp_data.calculate_distance(0, 7, 9)
            print(f"     Left elbow to left wrist: {dist:.4f}")
            
            # Distance between shoulders
            dist = kp_data.calculate_distance(0, 5, 6)
            print(f"     Left shoulder to right shoulder: {dist:.4f}")
        
        print("\n[OK] Analysis complete!")
    else:
        print("[ERROR] No keypoint files found")
        print("[INFO] Run src.py to generate keypoint data first")
