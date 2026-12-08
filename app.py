import os,json,uuid
from io import BytesIO
import numpy as np
import tensorflow as tf
from PIL import Image,UnidentifiedImageError
from flask import Flask,render_template,request
from db_helper import get_snake_by_class_id
from matching_helper import match_characteristics
BASE=os.path.dirname(os.path.abspath(__file__))
MODEL=os.path.join(BASE,"artifacts","snakeid_model.keras")
CLASSES=os.path.join(BASE,"artifacts","class_names.json")
UPLOAD=os.path.join(BASE,"static","uploads")
REF=os.path.join(BASE,"static","images","snakes")
os.makedirs(UPLOAD,exist_ok=True)
app=Flask(__name__); app.config["MAX_CONTENT_LENGTH"]=8*1024*1024
model=None; class_names=[]
OPTIONS={"bentuk_tubuh":["ramping","sedang","besar","panjang"],"bentuk_kepala":["oval","segitiga","memanjang"],"pola_tubuh":["polos","belang","bercorak","bergaris"],"warna_dominan":["hijau","cokelat","hitam","putih","kuning","abu-abu","merah"],"bentuk_ekor":["pendek","panjang","meruncing"]}
if os.path.exists(MODEL) and os.path.exists(CLASSES):
 model=tf.keras.models.load_model(MODEL)
 with open(CLASSES,encoding="utf-8") as f: class_names=json.load(f)
def info(cid):
 x=get_snake_by_class_id(cid) or {}
 refs=x.get("referensi_ilmiah",[])
 return {"class_id":cid,"common_name":x.get("nama_lokal",cid),"scientific_name":x.get("nama_ilmiah",""),"venom_note":x.get("status_bisa","Belum tersedia"),"venom_type":x.get("jenis_toksin","Belum tersedia"),"venom_components":x.get("komponen_venom","Belum tersedia"),"venom_effect":x.get("efek_venom","Belum tersedia"),"habitat":x.get("habitat","Belum tersedia"),"distribution":x.get("persebaran","Belum tersedia"),"ciri_fisik":x.get("ciri_fisik","Belum tersedia"),"diet":x.get("makanan","Belum tersedia"),"activity":x.get("aktivitas","Belum tersedia"),"references":refs,"evidence_note":x.get("catatan_bukti",""),"reference_image":f"/static/images/snakes/{cid}.jpg" if os.path.exists(os.path.join(REF,cid+".jpg")) else None}
def page(**kw): return render_template("index.html",model_ready=model is not None,characteristic_options=OPTIONS,**kw)
@app.route("/",methods=["GET","POST"])
def index():
 if request.method=="GET": return page()
 if request.form.get("mode")=="characteristics":
  chosen={}
  for k,opts in OPTIONS.items():
   v=request.form.get(k,"")
   if v not in opts: return page(error="Lengkapi semua karakteristik.")
   chosen[k]=v
  result=[]
  for m in match_characteristics(chosen)[:3]:
   x=info(m["class_id"]); x["score"]=m["score"]; result.append(x)
  return page(text_result=result)
 if model is None: return page(error="Model belum tersedia.")
 if "photo" not in request.files or not request.files["photo"].filename: return page(error="Pilih foto terlebih dahulu.")
 try:
  im=Image.open(BytesIO(request.files["photo"].read())).convert("RGB")
  fn=uuid.uuid4().hex+".jpg"; im.save(os.path.join(UPLOAD,fn),format="JPEG",quality=90)
  arr=np.expand_dims(np.asarray(im.resize((224,224)),dtype=np.float32),axis=0)
  probs=model.predict(arr,verbose=0)[0]
  if len(probs)!=len(class_names): raise ValueError("Jumlah keluaran model tidak cocok.")
  order=np.argsort(probs)[::-1][:3]; result=info(class_names[int(order[0])])
  result["confidence"]=round(float(probs[int(order[0])])*100,1); result["warning"]=float(probs[int(order[0])])<0.55
  result["top3"]=[]
  for i in order:
   x=info(class_names[int(i)]); result["top3"].append({"name":x["common_name"],"score":round(float(probs[int(i)])*100,1),"image_url":x["reference_image"]})
  return page(result=result,uploaded_image="/static/uploads/"+fn)
 except (UnidentifiedImageError,OSError,ValueError): return page(error="Foto tidak terbaca atau keluaran model tidak sesuai.")
@app.errorhandler(413)
def large(_): return page(error="Ukuran foto maksimal 8 MB."),413
if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=False)
