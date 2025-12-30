# ARCHER SWARM Changelog

All notable changes to the ARCHER SWARM project will be documented in this file.

## [2025-12-27] - TTS System Fixes

### 🐛 Fixed
- **F5-TTS API Initialization**: Fixed incorrect constructor parameters in `src/voice/tts.py:380-383`
  - Removed invalid `model` parameter from F5TTS constructor
  - Added required `ckpt_file` and `vocab_file` parameters
  - Updated synthesis method from `synthesize()` to `infer()`
  - Added proper reference audio handling for voice cloning

### 🔧 Technical Details
- **Root Cause**: F5-TTS API change caused `F5TTS.__init__() got an unexpected keyword argument 'model'` error
- **Solution**: Updated to use correct F5-TTS API with proper parameter structure
- **Impact**: TTS testing GUI should now work with F5-TTS as primary engine

### 📝 Notes
- F5-TTS requires reference audio for voice cloning (fundamental to the model)
- Added fallback to CLI approach if direct API fails
- Maintained backward compatibility with existing TTS engine fallback chain

---

## [2024-12-26] - F5-TTS Pivot

### ✨ Added
- **F5-TTS as Primary TTS Engine**: Switched from IndexTTS to F5-TTS for better RTX 5080 compatibility
- **Comprehensive Fallback System**: Added automatic fallback chain (F5-TTS → Coqui → Bark → Kokoro → Console)
- **Updated Documentation**: Created F5-TTS pivot documentation and implementation guides

### 🔄 Changed
- **TTS Engine Priority**: F5-TTS is now primary, IndexTTS disabled due to CUDA compatibility issues
- **GUI Integration**: Updated ARCHER GUI to use F5-TTS testing interface

---

## Earlier Changes

Please refer to individual documentation files for changes prior to December 2024.

---

## Format Guide

- **🐛 Fixed**: Bug fixes and error corrections
- **✨ Added**: New features and capabilities  
- **🔄 Changed**: Modifications to existing functionality
- **🔧 Technical Details**: Implementation notes and technical context
- **📝 Notes**: Additional context and important reminders

---

*This changelog follows the [Keep a Changelog](https://keepachangelog.com/) format and was created on 2025-12-27.*