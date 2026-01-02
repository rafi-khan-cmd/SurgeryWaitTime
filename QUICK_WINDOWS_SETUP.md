# Quick Windows Setup Guide for Power BI

## 🎯 Fastest Path to Power BI on Mac

---

## Option 1: UTM (FREE - 30 minutes)

### Step 1: Install UTM (5 minutes)
1. Open Mac App Store
2. Search "UTM"
3. Click "Get" (FREE)
4. Install

**OR download from:** https://mac.getutm.app/

### Step 2: Download Windows 11 (10 minutes)
1. Go to: https://www.microsoft.com/software-download/windows11
2. Click "Download Now" under "Download Windows 11 Disk Image (ISO)"
3. Select "Windows 11 (multi-edition ISO)"
4. Download (large file, ~5GB)
5. Save to Downloads folder

### Step 3: Create VM in UTM (10 minutes)
1. Open UTM
2. Click "+" button
3. Select "Virtualize"
4. Select "Windows"
5. Click "Browse" and select Windows 11 ISO from Downloads
6. Set:
   - Memory: 4096 MB (4GB) minimum, 8192 MB (8GB) if you have enough RAM
   - CPU Cores: 2 (or more if available)
   - Storage: 60 GB minimum
7. Click "Save"
8. Click the play button to start VM

### Step 4: Install Windows 11 (15 minutes)
1. Follow Windows installation wizard
2. **Skip license key** when asked (click "I don't have a product key")
3. Choose Windows 11 Home or Pro
4. Complete installation
5. Set up Windows (create account, etc.)
6. **Note:** You'll see a watermark but Windows works perfectly

### Step 5: Install Power BI Desktop (5 minutes)
1. Open Microsoft Edge in Windows VM
2. Go to: https://powerbi.microsoft.com/desktop/
3. Click "Download free"
4. Run installer
5. Complete installation
6. **Done!** Power BI Desktop is ready

**Total time: ~45 minutes | Total cost: $0**

---

## Option 2: Parallels Desktop (EASIEST - 20 minutes)

### Step 1: Install Parallels (5 minutes)
1. Go to: https://www.parallels.com/products/desktop/
2. Download Parallels Desktop
3. Install (14-day free trial available)
4. Open Parallels

### Step 2: Install Windows (15 minutes)
1. Parallels will automatically offer to install Windows 11
2. Follow the wizard
3. Parallels handles everything automatically
4. Windows installs seamlessly

### Step 3: Install Power BI Desktop (5 minutes)
1. Windows opens in Parallels window
2. Open browser
3. Go to: https://powerbi.microsoft.com/desktop/
4. Download and install Power BI Desktop
5. **Done!**

**Total time: ~25 minutes | Total cost: $100/year after trial**

---

## ✅ Once Windows is Set Up

### Quick Test:
1. Open Power BI Desktop
2. It should open successfully
3. You're ready to build!

### Next Steps:
1. **Export your data:**
   ```bash
   # On your Mac terminal
   cd /Users/rafiulalamkhan/SurgeryWaitTime
   python export_for_powerbi.py
   ```

2. **In Power BI Desktop:**
   - Get Data → Text/CSV
   - Select: `data/processed/powerbi_export.csv`
   - Load data

3. **Add DAX measures:**
   - Copy from `powerbi/DAX_MEASURES.txt`
   - Paste into Power BI

4. **Build dashboards:**
   - Follow `powerbi/POWERBI_BUILD_GUIDE.md`
   - Build all 8 pages

5. **Publish:**
   - Click "Publish" in Power BI Desktop
   - Get shareable link
   - Add to your portfolio

---

## 💡 Quick Tips

### Performance Tips:
- **Allocate enough RAM**: 4GB minimum, 8GB if you have it
- **Close other apps** when running VM
- **Use SSD** if possible (faster)
- **Allocate 2+ CPU cores** if available

### Windows Without License:
- Windows 11 works **fully functional** without license
- Only difference: watermark in bottom right
- **Power BI Desktop works perfectly**
- No performance impact
- Can buy license later if you want ($139)

### File Sharing:
- **UTM/Parallels**: Can share files between Mac and Windows
- Easy to transfer files
- Export data from Mac, import in Windows

---

## 🆘 Troubleshooting

### VM Won't Start:
- Check you have enough disk space (60GB+)
- Check you allocated enough RAM (4GB+)
- Restart your Mac and try again

### Windows Installation Fails:
- Try downloading Windows ISO again
- Check ISO file isn't corrupted
- Allocate more storage space

### Power BI Slow:
- Allocate more RAM to VM (8GB+)
- Close other apps
- Give VM more CPU cores

### Can't Install Power BI:
- Make sure Windows is fully installed
- Try downloading Power BI installer again
- Check internet connection in VM

---

## 🎯 Recommended: Start with UTM (FREE)

**Why:**
1. ✅ Completely free
2. ✅ Works great on Apple Silicon (M1/M2/M3)
3. ✅ Easy enough to set up
4. ✅ You can always upgrade to Parallels later if needed

**You can have Power BI Desktop running in under an hour, completely free!**

---

## 📞 Need Help?

**UTM Support:**
- Documentation: https://docs.getutm.app/
- GitHub: https://github.com/utmapp/UTM
- Community: Very helpful

**Parallels Support:**
- Excellent support and documentation
- 14-day free trial to test
- Easy to use

---

**Once Windows is set up, you're 80% done!** All the Power BI resources are already created and ready to use. 🚀

