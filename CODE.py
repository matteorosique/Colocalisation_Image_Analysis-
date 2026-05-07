import os
import csv
from java.io import File
from ij import IJ
from ij.plugin import ChannelSplitter
from ij.plugin.frame import RoiManager
from ij.plugin import ImageCalculator
from ij.measure import ResultsTable
from ij import WindowManager

# Naming your list:
Name = [] #Name : name of your images
X = [] #1st channel
Y = [] #2nd channel
Merg = [] #merge list

input_dir = "/way/to/get/images"
output_dir = "/way/to/save/data"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

for f in os.listdir(input_dir):
    if not f.endswith(".czi"):
        continue

    path = os.path.join(input_dir, f)
    imp = IJ.openImage(path)
    
    Name.append(f)

    if imp is None:
        print("Erreur d'ouverture")
        continue

    channels = ChannelSplitter.split(imp)

    for i, ch in enumerate(channels):
        if i not in [2, 3]: #choose your channels
            ch.close()
            continue

        IJ.run(ch, "8-bit", "")
        IJ.run(ch, "Subtract Background...", "rolling=50")
        IJ.run(ch, "Median...", "radius=2")
        IJ.run(ch, "Enhance Contrast...", "saturated=0.35")
        IJ.run(ch, "Auto Threshold", "method=Moments")
        IJ.run(ch, "Options...", "black")
        IJ.run(ch, "Convert to Mask", "")
        IJ.run(ch, "Watershed", "")
        IJ.run(ch, "Despeckle", "")
        IJ.run("Clear Results")
        
        rm = RoiManager.getInstance()
        if rm is None:
            rm = RoiManager()

        rm.reset()

        IJ.run(ch, "Analyze Particles...", "size=0.05-10 add")

        count = rm.getCount()
        
        if i==2:
            X.append(count)
        elif i==3: 
            Y.append(count)
            
        
        if i == 2:
            IJ.run(ch, "Red", "")
        elif i == 3:
            IJ.run(ch, "Green", "")
        else:
            continue
        
        if i==2:
            treated_c2 = ch.duplicate()
            save_img = treated_c2
        elif i==3:
            treated_c3 = ch.duplicate()
            save_img = treated_c3
            
        
        out_name = f.replace(".czi", "_ch{}_automat.tif".format(i))
        out_path = os.path.join(output_dir, out_name)

        IJ.saveAs(save_img, "Tiff", out_path)
        
        ch.close()
    
    imp_and = ImageCalculator().run("AND create", treated_c2, treated_c3)
    
    IJ.run("Clear Results")
    
    rm = RoiManager.getInstance()
    if rm is None:
        rm = RoiManager()

    rm.reset()

    IJ.run(imp_and, "Analyze Particles...", "size=0.05-10 add")

    count = rm.getCount()
    Merg.append(count)
    
    IJ.run(imp_and, "Yellow", "")
    
    merge_name=f.replace(".czi", "_merge.tif")
    merge_path = os.path.join(output_dir, merge_name)
    IJ.saveAs(imp_and, "Tiff", merge_path) 

imp.close()

file_names = [
    f for f in os.listdir(input_dir)
    if os.path.isfile(os.path.join(input_dir, f))]

names = [os.path.basename(f) for f in file_names]
names = [os.path.splitext(n)[0] for n in names]

print(Name)
print(X)
print(Y)
print(Merg)



File(output_dir).mkdirs()
file_path = os.path.join(output_dir, "_resultats.csv")

with open(file_path, "w") as f:
    writer = csv.writer(f, delimiter=';')
    
    writer.writerow(["Images", "X", "Y", "Merge"])
     
    for i in range(len(Name)):
        writer.writerow([Name[i], X[i], Y[i], Merg[i]])
        
        print("CSV sauvegardé ici :", file_path)



    
    