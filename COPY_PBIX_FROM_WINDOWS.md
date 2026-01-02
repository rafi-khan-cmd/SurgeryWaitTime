# How to Copy .pbix File from Windows VM to Mac

## Step 1: Find Your .pbix File on Windows

1. **Open your Windows VM** (Parallels)
2. **Open File Explorer** in Windows
3. **Check these common locations:**
   - `C:\Users\YourName\Documents\`
   - `C:\Users\YourName\Desktop\`
   - `C:\Users\YourName\OneDrive\Documents\` (if using OneDrive)
   - Or wherever you saved it when you clicked "Save" in Power BI

4. **Look for a file ending in `.pbix`**
   - Example: `surgery_wait_times.pbix` or `dashboard.pbix`

## Step 2: Copy to Mac (Easiest Method)

### Option A: Drag and Drop (Easiest)
1. In **Windows VM**, locate your `.pbix` file
2. **Drag the file** from Windows File Explorer
3. **Drop it** onto your Mac Desktop (or any Mac folder)
4. The file will be copied to your Mac automatically

### Option B: Use Shared Folder
1. In **Windows VM**, open File Explorer
2. Look in the sidebar for **"Mac"** folder (Parallels creates this)
3. Navigate to: `Mac → Users → rafiulalamkhan → SurgeryWaitTime → powerbi`
4. **Copy** your `.pbix` file
5. **Paste** it into that folder

### Option C: Save Directly to Shared Location
1. In **Power BI Desktop** (Windows), click **File → Save As**
2. Navigate to: `\\Mac\Users\rafiulalamkhan\SurgeryWaitTime\powerbi\`
3. Save as: `surgery_wait_times_dashboard.pbix`
4. The file will be saved directly to your Mac!

## Step 3: Verify File is on Mac

Once copied, the file should be at:
```
/Users/rafiulalamkhan/SurgeryWaitTime/powerbi/surgery_wait_times_dashboard.pbix
```

## Step 4: Tell Me When It's Done

Once the file is on your Mac in the project folder, let me know and I'll:
- Verify it's there
- Update the README to reference it
- Make sure it's included in the GitHub structure
- Update documentation

---

## Quick Check: Where Did You Save It?

**In Power BI Desktop:**
1. Click **File → Recent** (to see where you last saved)
2. Or click **File → Save As** (to see the current location)

**Common Windows locations:**
- Documents folder
- Desktop
- Downloads folder

---

## Alternative: If You Can't Find It

If you can't find the file:
1. **Re-save it** in Power BI Desktop
2. **Save directly to the shared Mac folder** (Option C above)
3. Or **save to Windows Desktop**, then drag to Mac

