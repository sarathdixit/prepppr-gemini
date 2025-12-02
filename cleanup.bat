@echo off
REM Cleanup unused files

echo Removing unused test files and old documentation...

del /q test_math.json 2>nul
del /q test_simple.js 2>nul
del /q MATH_FIX_README.md 2>nul
del /q MATH_FORMAT.md 2>nul
del /q tiptap_schema.py 2>nul

echo.
echo Cleanup complete!
echo.
echo Removed files:
echo - test_math.json (test file)
echo - test_simple.js (test file)
echo - MATH_FIX_README.md (old, replaced by CONVERT_GUIDE.md)
echo - MATH_FORMAT.md (duplicate info, in QUICK_REFERENCE.md)
echo - tiptap_schema.py (unused Python TipTap schema)
echo.
echo Remaining documentation:
echo - README_TIPTAP.md (Original TipTap guide)
echo - QUICK_START.md (Getting started guide)
echo - QUICK_REFERENCE.md (Command reference)
echo - CONVERT_GUIDE.md (Converter commands)
echo.
