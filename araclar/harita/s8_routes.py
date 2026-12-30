from router import *
import sys,time
TUM=(-1518,963,40); POST=(-1489,1100,45)
AB='ataturk bulvar'; MM='mehmetcik'; ACM='ahmet cemal m'
BEL=(AB,(-1213,1190)); TEL=(AB,(-946,1043)); MET=(-800,945,45)
VALI=(-566,985,45); LISE=(-191,920,50); FIND=(-60,905,60)
R={}
def add(k,ad,uclar,ileri,geri=None,tur='dolmus',renk='#7a3fb0',not_=''): R[k]=dict(ad=ad,uc=uclar,yon=[ileri,geri],tur=tur,renk=renk,not_=not_)
add('62','TUM – Kuğukent – Yeni Otogar',('Merkez (TUM)','Yeni Otogar'),
 [('TUM Kalkış',TUM),('Postane',POST),('Büyükşehir Belediyesi',BEL),('Teleferik Üstgeçit',TEL),('Meteoroloji',MET),
  ('Sanayiciler Caddesi',(AB,(-380,760))),('Atatürk Blv. Alt Geçit',(AB,(-150,640))),('Öğretmenler Sitesi',(AB,(60,520))),
  ('PTT Başmüdürlüğü',(AB,(334,440))),('Yeni Valilik',(AB,(595,300))),('İl Emniyet Müdürlüğü',(AB,(841,260))),
  ('918 Sokak',('^918 ',(1150,60))),('919 Sokak',('^919 ',)),('925 Sokak',('^925 ',)),('Rıza Şimşek Caddesi',('^riza simsek',)),('Kuğukent A4',('kugukent cad',(1541,-640))),
  ('1030 Sokak',('^1030 ',)),('1024 Sokak',('^1024 ',)),('1005 Sokak',('^1005 ',)),('Kuğukent Caddesi',('kugukent cad',(1330,-780))),('933 Sokak',('^933 ',)),('Yeni Otogar',(740,-1700,60))])
add('63','Merkez – Akyazı – Durugöl',('Cumhuriyet Meydanı','Durugöl'),
 [('Cumhuriyet Meydanı',TUM),('Büyükşehir Belediyesi',BEL),('Teleferik Üstgeçit',TEL),('Meteoroloji',MET),('Vali Konağı',VALI),('Ordu Lisesi',LISE),('Altınfındık İlkokulu',FIND),
  ('Erol Ataşan Bulvarı',('erol atasan',(200,820))),('290 Sokak',('^290 ',)),('295 Sokak',('^295 ',)),('A.C. Mağden Cad. Köprü',(ACM,(480,555))),('794 Sokak',(ACM,(690,500))),('Fen Lisesi',(ACM,(1000,430))),
  ('A.C. Mağden Caddesi',(ACM,(1120,420))),('806 Sokak',('^806 ',)),('817 Sokak',('^817 ',(1275,640))),('821 Sokak',('^821 ',)),('818 Sokak',('^818 ',)),('Yavuz Sultan Selim Cad.',('yavuz sultan',(1610,850))),
  ('Meslek Yüksekokulu',(1760,1010,45)),('Durugöl Plaj Mevkii',('15 temmuz',(2060,1010))),('Sabahnur Malatyalıoğlu Cad.',('sabahnur',)),('Recep Kara Spor Salonu',(2391,905,90)),('Durugöl Stadyum',(2640,800,120)),
  ('Soya Caddesi',('^soya',(2700,800))),('Soya Cad. 1097 Sokak',('^soya',(2780,720))),('1092 Sokak',('^1092 ',)),('1084 Sokak',('^1084 ',)),('1080 Sokak',('^1080 ',)),('1065 Sokak',('^1065 ',)),('1061 Sokak',('^1061 ',)),('851 Sokak',('^851 ',)),('Gazeteci Kazım Vardal Sk.',('kazim vardal',(1900,400))),('Durugöl (son durak)',('^849 ',))],
 [('Durugöl',('^849 ',)),('Gazeteci Kazım Vardal Sk.',('kazim vardal',(1900,400))),('851 Sokak',('^851 ',)),('1061 Sokak',('^1061 ',)),('1065 Sokak',('^1065 ',)),('1078 Sokak',('^1078 ',)),('1084 Sokak',('^1084 ',)),('1085 Sokak',('^1085 ',(2800,500))),
  ('Soya Cad. 1106 Sokak',('^soya',(2870,560))),('Soya Cad. 1096 Sokak',('^soya',(2790,700))),('Soya Caddesi',('^soya',(2700,800))),('15 Temmuz Cad. Stadyum',('15 temmuz',(2450,960))),('15 Temmuz Cad. Plaj',('15 temmuz',(2060,1010))),('15 Temmuz Cad. MYO',('15 temmuz',(1760,1010))),
  ('816 Sokak',('^816 ',)),('821 Sokak',('^821 ',(1310,730))),('808 Sokak',('^808 ',(1150,594))),('806 Sokak',('^806 ',)),('A.C. Mağden Caddesi',(ACM,(1120,420))),('Fen Lisesi',(ACM,(1000,430))),('795 Sokak',(ACM,(830,440))),('794 Sokak',(ACM,(690,500))),('781 Sokak',(ACM,(520,545))),
  ('291 Sokak',('^291 ',(300,640))),('290 Sokak',('^290 ',)),('Ordu Lisesi',LISE),('Mehmetçik Bulvarı',(MM,(-480,950))),('Teleferik Yöresel Pazar',(AB,(-920,1035))),('Şadırvan',(AB,(-1380,1290))),('Cumhuriyet Meydanı',TUM)],renk='#d8452e')
add('61','Atasanayi – Merkez – Eğitim Araştırma Hast.',('Eğitim Araştırma Hastanesi','Atasanayi'),
 [('Öceli Cad. Mezarlık',('oceli cad',(-1800,20))),('Eğitim Araştırma Hastanesi',(-1590,180,70)),('384 Sokak',('^384 ',)),('Bekir Sıtkı Pamuk Cad.',('bekir sitli',(-1230,420))),('360 Sokak',('bekir sitli',(-1300,640))),
  ('Fevzi Çakmak Caddesi',('fevzi cakmak',(-1335,800))),('Yüncüler Sokak',('fevzi cakmak',(-1345,960))),('Barbaros Caddesi',('barbaros',(-1300,1000))),('Barbaros Cad. Fatma Hatun Sk.',('barbaros',(-1180,900))),
  ('Serdarzade Mustafa Efendi Cad.',('^serdar',(-1080,600))),('Dr. Sadık Ahmet Cad. 348 Sk.',('sadik ahmet',(-1150,560))),('Dr. Sadık Ahmet Caddesi',('sadik ahmet',(-960,650))),('Kahraman Sağra Cad. Giriş',('kahraman sagra',(-870,640))),
  ('Atatürk İlköğretim Okulu',(-705,650,70)),('301 Sokak',('^301 ',)),('Meteoroloji',MET),('Vali Konağı',VALI),('Ordu Lisesi',LISE),('Altınfındık İlkokulu',FIND),('Erol Ataşan Bulvarı',('erol atasan',(200,860))),
  ('Gazi Köprüsü',(453,856,60)),('15 Temmuz Milli İrade Cad.',('15 temmuz',(560,950))),('A.C. Mağden Huzurevi',('15 temmuz',(690,950))),('Ordu Kültür Sanat Merkezi',('15 temmuz',(880,960))),
  ('Anadolu Lisesi',(700,600,70)),('Fen Lisesi',(ACM,(1000,430))),('A.C. Mağden Caddesi',(ACM,(1120,420))),('817 Sokak',('^817 ',(1275,640))),('821 Sokak',('^821 ',(1400,730))),
  ('830 Sokak',('^830 ',)),('838 Sokak',('^838 ',)),('919 Sokak',('^919 ',)),('925 Sokak',('^925 ',)),('966 Sokak',('^966 ',)),('936 Sokak',('^936 ',)),('933 Sokak',('^933 ',)),('1013 Sokak',('^1013 ',)),
  ('Arif Hikmet Onat Cad.',('arif hikmet onat',(950,-980))),('İl Afet Müdürlüğü (AFAD)',('arif hikmet onat',(698,-960))),('731 Sokak',('^731 ',)),('744 Sokak',('^744 ',)),('761 Sokak',('^761 ',)),('Atasanayi',(150,-1900,90)),('Atasanayi (son durak)',(110,-2040,90))],renk='#1f7f4c')
add('52','Üniversite – Atatürk Bulvarı – Merkez',('Üniversite','Merkez'),
 [('Üniversite (kalkış)',(6190,60,120)),('Ordu Üniversitesi',(6150,205,40)),('Mustafa Kemal Blv. 1331 Sokak',(5650,220,40)),('Mustafa Kemal Blv. Migros',('mustafa kemal b',(5200,260))),('Cumhuriyet Mah. Muhtarlığı',('mustafa kemal b',(4700,280))),
  ('Dörtyol',('mustafa kemal b',(4026,242))),('Atatürk Blv. Melet',(AB,(3300,90))),('Siteler',(AB,(2850,60))),('OBB Durugöl',(AB,(2450,60))),('Şht. Hakim Onur Alan',(AB,(1980,80))),('Karşıyaka Üstgeçit',(AB,(1585,101))),('880 Sokak',(AB,(1370,140))),
  ('YEDAŞ',(AB,(1053,200))),('İl Jandarma',(AB,(780,280))),('İl Nüfus Müdürlüğü',(AB,(560,320))),('PTT Başmüdürlüğü',(AB,(334,440))),('Adnan Kahveci',(AB,(100,520))),('Atatürk Blv. Alt Geçit',(AB,(-150,640))),
  ('Teleferik Yöresel Pazar',(AB,(-920,1035))),('Şadırvan',(AB,(-1380,1290))),('Kültür Caddesi',POST),('Cumhuriyet Meydanı (TUM)',TUM)],renk='#1f5fb8')
DOG=(-173,-948,80)
add('64','Akyazı – Durugöl – Devlet Hastanesi – Doğakent',('Meslek Yüksekokulu','Doğakent'),
 [('Meslek Yüksekokulu',(1760,1010,45)),('Durugöl Plaj Mevkii',('15 temmuz',(2060,1010))),('Sabahnur Malatyalıoğlu Cad.',('sabahnur',)),('Recep Kara Spor Salonu',(2391,905,90)),('Durugöl Stadyum',(2640,800,120)),
  ('Soya Caddesi',('^soya',(2700,800))),('Soya Cad. 1097 Sokak',('^soya',(2780,720))),('1092 Sokak',('^1092 ',)),('1084 Sokak',('^1084 ',)),('1080 Sokak',('^1080 ',)),('1065 Sokak',('^1065 ',)),('1070 Sokak',('^1070 ',(2600,140))),('Soya Sapağı',(2810,70,50)),
  ('Siteler',(AB,(2700,60))),('OBB Durugöl',(AB,(2450,60))),('Şht. Hakim Onur Alan',(AB,(1980,80))),('Karşıyaka Üstgeçit',(AB,(1585,101))),('880 Sokak',(AB,(1370,140))),
  ('YEDAŞ',(AB,(1053,200))),('İl Jandarma',(AB,(780,280))),('İl Nüfus Müdürlüğü',(AB,(560,320))),('PTT Başmüdürlüğü',(AB,(334,440))),('Adnan Kahveci',(AB,(100,520))),('Atatürk Blv. Alt Geçit',(AB,(-150,640))),('276 Sokak',(AB,(-500,790))),
  ('Yenimahalle 308 Sokak',('^308 ',(-740,700))),('Alparslan Türkeş Cad.',('alparslan turkes',)),('Tifli Caddesi',('tifli',)),('Kahraman Sağra Cad. 319 Sk.',('kahraman sagra',(-560,500))),('Okullar Caddesi',('^okullar',(-440,560))),('15 Temmuz İlkokulu',(-375,420,70)),
  ('325 Sokak',('ismet pasa cad',(-200,320),(-200,300))),('Zübeyde Hanım Cad.',('zubeyde',(-300,30))),('İmam Hatip',('zubeyde',(-280,-60))),('Şht. Şenel Şahin Sk.',('senel sahin',(-400,-200))),('Devlet Hastanesi Sapağı',('fahrettin onsel',(-480,-380))),
  ('Devlet Hastanesi',(-540,-440,90)),('Dr. Fahrettin Önsel Cad.',('fahrettin onsel',(-420,-700))),('Polatlı Şehitleri Cad.',('polatli sehitleri',(-100,-1000))),('573 Sokak',('^573 ',)),('Doğakent (son durak)',DOG)],renk='#d99a1c')
add('54B','Doğakent – Devlet Hast. – Postane – Kirazlimanı',('Doğakent','Kirazlimanı'),
 [('Doğakent',DOG),('Dr. Fahrettin Önsel Cad.',('fahrettin onsel',(-420,-700))),('Devlet Hastanesi',(-540,-440,90)),('Zübeyde Hanım 328 Sk.',('zubeyde',(-340,60))),('Cumartesi Pazarı',('zubeyde',(-480,380))),
  ('Şht. Necati Aydın Sk.',('necati aydin',(-640,280))),('Doğumevi',(-940,215,60)),('Bekir Sıtkı Pamuk Cad.',('bekir sitli',(-1230,420))),('Fevzi Çakmak Caddesi',('fevzi cakmak',(-1335,800))),('Yüncüler Sokak',('fevzi cakmak',(-1345,960))),
  ('Stadyum',('stadyum cad',(-1460,1040))),('Ulugazi Caddesi',('ulugazi',(-1760,1100))),('Kışla Caddesi',('^kisla cad',(-1700,1330))),('Taşbaşı 153 Sokak',(-1700,1840,45)),('132 Sokak',(-1740,2225,60)),('118 Sokak',('sitkican',(-1800,2470))),('Sıtkıcan Caddesi',('sitkican',(-1950,2780))),('Kirazlimanı (son durak)',(-2049,3170,80))],renk='#b0305f')
add('53A','Kumbaşı – Teleferik – Üniversite – Şehir Hastanesi',('Kumbaşı','Şehir Hastanesi'),
 [('Kumbaşı',(-4500,4745,80)),('Kumbaşı Limanı',(-3700,4650,60)),('Güzelyalı',(-2330,3560,140)),('Kirazlimanı',(-1960,2800,70)),('Taşbaşı',(AB,(-1600,1900))),('Yalı Camii',(AB,(-1300,1255))),('Büyükşehir Belediyesi',BEL),('Teleferik Üstgeçit',TEL),('Meteoroloji',MET),
  ('Atatürk Blv. Alt Geçit',(AB,(-150,640))),('PTT Başmüdürlüğü',(AB,(334,440))),('Yeni Valilik',(AB,(595,300))),('İl Emniyet Müdürlüğü',(AB,(841,260))),('Karşıyaka Üstgeçit',(AB,(1585,101))),('Adliye',(AB,(2027,60))),('Siteler',(AB,(2700,30))),('Melet Köprüsü',(AB,(3300,60))),
  ('Dörtyol',('mustafa kemal b',(4026,242))),('Cumhuriyet Mah. Muhtarlığı',('mustafa kemal b',(4700,280))),('Ordu Üniversitesi',(6150,205,40)),('Şehir Hastanesi',(6195,-380,150))],tur='otobus',renk='#0f8b8d')
add('57','TOKİ – Yeni Otogar – Akyazı – Üniversite',('Eskipazar TOKİ','Üniversite'),
 [('Eskipazar TOKİ',(1090,-3080,120)),('Yeni Otogar',(760,-1690,60)),('Akyazı',(1275,300,90)),('817 Sokak',('^817 ',(1275,640))),('Meslek Yüksekokulu',(1760,1010,45)),('Durugöl Plaj Mevkii',('15 temmuz',(2060,1010))),('Durugöl Stadyum',(2640,800,120)),('Soya Caddesi',('^soya',(2780,720))),
  ('Soya Sapağı',(2810,70,50)),('Melet Köprüsü',(AB,(3300,60))),('Dörtyol',('mustafa kemal b',(4026,242))),('Cumhuriyet Mah. Muhtarlığı',('mustafa kemal b',(4700,280))),('Ordu Üniversitesi',(6150,205,40)),('Şehir Hastanesi',(6195,-380,150))],tur='otobus',renk='#5a7d2a')
add('BZT','Merkez – Boztepe seyir terası',('Merkez','Boztepe'),
 [('Cumhuriyet Meydanı',TUM),('Selimiye',(-1700,870,70)),('Nizamettin Caddesi',(-2330,20,90)),('Aybastı yolu ayrımı',(-2900,900,400)),('Teleferik üst istasyon',(-3131,1621,110)),('Boztepe Seyir Terası',(-3034,1821,90))],tur='otobus',renk='#8c5a2b')
add('HVL','Otogar – Ordu-Giresun Havalimanı',('Yeni Otogar','Havalimanı'),
 [('Yeni Otogar',(740,-1700,60)),('Karşıyaka',(1585,101,90)),('Adliye',(AB,(2027,60))),('Dörtyol',(4026,242,60)),('Ordu Üniversitesi',(6190,250,130)),('Turnasuyu',(8900,150,900)),('Gülyalı',(12500,-900,1200)),('Ordu-Giresun Havalimanı',(15560,-1240,250))],tur='sehirlerarasi',renk='#33475b')
if __name__=='__main__':
    sel=sys.argv[1:] or list(R); OUT={}
    for k in sel:
        OUT[k]=dict(R[k]); ys=[]
        a,b=R[k]['yon']
        if b is None: b=[(n.replace(' (son durak)','').replace(' (kalkış)',''),s) for n,s in a[::-1]]
        for q,y in enumerate((a,b)):
            t=time.time()
            try: full,P,h,S=build(y)
            except Exception as ex: print(k,q,'HATA',ex); continue
            D=np.diff([s[1] for s in S]); L=np.hypot(*np.diff(P,axis=0).T).sum()
            big=[(S[i][0],S[i+1][0],round(D[i])) for i in range(len(D)) if D[i]>1100 or D[i]<25]
            cl=collections.Counter()
            for j in full: cl[E[DE[j][0]]['cls']]+=LEN[DE[j][0]]
            wrong=[(E[DE[j][0]]['name'],round(LEN[DE[j][0]])) for j in full if E[DE[j][0]]['ow'] and DE[j][1]==1]
            rep=len(full)-len(set(DE[j][0] for j in full))
            print(k,['ileri','geri'][q],f'{L:.0f} m',len(S),'durak',f'{time.time()-t:.1f}s','tekrar',rep,'ters',wrong,'sinif',{a:round(v) for a,v in cl.items()}); print('    araliklar',big)
            ys.append(dict(e=[(DE[j][0],DE[j][1]) for j in full],P=P,h=h,S=S))
        OUT[k]['ys']=ys
    if not sys.argv[1:]: pickle.dump(OUT,open(DD+'routes.pkl','wb'))
