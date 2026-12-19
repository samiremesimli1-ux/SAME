"""BDU Mühazirə dərsinin qiymətləndirilməsi forması, pp. 2–4, 6–9."""
VERSION = "BDU-2026-v1"
GROUPS = [
("1","Sillabus, dərs planı və təlim nəticələrinə uyğunluq",20),
("2","Mövzunun izahı",30),
("3","Müəllimin nitqi",15),
("4","Elmi səviyyə və aktuallıq",15),
("5","Tələbələrin dərsdə aktivliyi",20)]
# Bands in descending order: full, mostly, partial, not compliant.
DATA = [
("1.1","Mövzunun sillabusa və plana uyğunluğu",5,[(5,5,"Həftənin mövzusu tam həcmdə keçilir"),(4,4,"Əsasən uyğundur, həcmdə kiçik kənarlaşma"),(2,3,"Yalnız bir hissə və ya başqa həftənin mövzusu"),(0,1,"Mövzu sillabusda yoxdur")],"syllabus"),
("1.2","Mövzunun plana uyğun keçirilməsi",5,[(5,5,"Mərhələlər ardıcıl, vaxt bölgüsünə tam əməl olunur"),(4,4,"Bir mərhələdə vaxt pozulur"),(2,3,"Ardıcıllıq pozulur, mərhələlər buraxılır"),(0,1,"Plan hiss olunmur")],"syllabus"),
("1.3","Təlim nəticələrinə xidmət etməsi",6,[(6,6,"Məqsəd və təlim nəticələri əvvəldə elan edilir, məzmun onlara yönəlir"),(4,5,"Elan edilmir, amma məzmun nəticələrə uyğundur"),(2,3,"Məqsəd aydın deyil, əlaqə zəifdir"),(0,1,"Məqsəd elan olunmur, əlaqə yoxdur")],"syllabus"),
("1.4","Ədəbiyyatın sillabusla uzlaşması",4,[(4,4,"Sillabusdakı əsas ədəbiyyata açıq istinad"),(3,3,"İstinad əsasən əlavə mənbələrə"),(1,2,"Ötəri və ya qeyri-dəqiq istinad"),(0,0,"Mənbə adı çəkilmir")],"syllabus"),
("2.1","Anlayışların məntiqi ardıcıllığı",8,[(8,8,"Sadədən mürəkkəbə, əvvəlki biliklərlə əlaqə"),(6,7,"Ardıcıllıq var, əvvəlki biliklərlə əlaqə zəif"),(3,5,"Dağınıq və sıçrayışlı izah"),(0,2,"Məntiqi ardıcıllıq yoxdur")],"transcript"),
("2.2","İzahın aydınlığı və dəqiqliyi",8,[(8,8,"Terminlər dəqiq, auditoriya səviyyəsinə uyğun, çətin hissələr açılır"),(6,7,"Aydın izah, çətin hissələrə az diqqət"),(3,5,"Bəzi terminlər izahsız və ya qeyri-dəqiq"),(0,2,"Anlaşılmır, ciddi səhvlər")],"transcript"),
("2.3","Nümunələr və əyani vasitələr",7,[(7,7,"Real həyat, peşə və ya tədqiqat nümunələri, sxem/qrafik/əyani vasitələr"),(5,6,"Nümunələr var, əyani vasitə az"),(3,4,"Bir-iki ümumi nümunə"),(0,2,"Yalnız nəzəri izah")],"visual"),
("2.4","Əsas fikirlərin yekunlaşdırılması",7,[(7,7,"Hər hissədə və sonda yekun, növbəti mövzu ilə əlaqə"),(5,6,"Yalnız sonda yekun"),(3,4,"Qısa və formal yekun"),(0,2,"Yekun yoxdur")],"transcript"),
("3.1","Ədəbi dil normaları və elmi üslub",5,[(5,5,"Qrammatika, terminologiya və elmi üslub düzgün"),(4,4,"Əsasən düzgün, bir neçə kiçik səhv"),(2,3,"Üslub tez-tez pozulur, terminoloji səhvlər"),(0,1,"Ciddi nitq pozuntuları")],"transcript"),
("3.2","Diksiya, temp, səs tonu və intonasiya",5,[(5,5,"Aydın nitq, qeyd aparmaq mümkün, vurğular"),(4,4,"Temp bəzən sürətlənir"),(2,3,"Çox sürətli və ya monoton, bəzən eşidilmir"),(0,1,"Nitqi izləmək mümkün deyil")],"human_audio"),
("3.3","Auditoriya ilə ünsiyyət və peşəkar davranış",5,[(5,5,"Göz təması, jest və mimika yerində, sərbəst canlı danışıq"),(4,4,"Əsasən sərbəst, arabir mətnə baxır"),(2,3,"Çox vaxt slayd/kağız oxuyur"),(0,1,"Tam oxuyur, auditoriya ilə təmas yoxdur")],"human_video"),
("4.1","Elmi dəqiqlik və mövzunu dərindən bilməsi",8,[(8,8,"Faktlar doğru, dərin bilik, geniş dünyagörüşü"),(6,7,"Faktlar doğru, yaxşı bilik, dərinlik az"),(3,5,"Kiçik faktiki səhvlər, suallarda çətinlik"),(0,2,"Ciddi elmi səhvlər")],"reference"),
("4.2","Məzmunun aktuallığı və tədqiqatla əlaqəsi",7,[(7,7,"Son elmi nəticələr və öz tədqiqatına istinad"),(5,6,"Müasir mənbələr, öz tədqiqatı yoxdur"),(3,4,"Köhnəlmiş mənbələr"),(0,2,"Aktuallıq yoxdur")],"reference"),
("5.1","İnteraktiv üsullar və düşündürən suallar",7,[(7,7,"Sual-cavab, müzakirə, sorğu, keys və düşündürən suallar sistemli"),(5,6,"Bir neçə interaktiv element"),(3,4,"Yalnız formal suallar"),(0,2,"Tam monoloq")],"transcript"),
("5.2","Tələbələrin fəallığı və inklüziv mühit",6,[(6,6,"Çoxu qoşulur, hörmət, ədalət və intizam"),(4,5,"Fəallıq bir neçə tələbə ilə məhdud"),(2,3,"Zəif fəallıq, intizam problemi"),(0,1,"Passivlik və ya qeyri-ədalətli münasibət")],"human_video"),
("5.3","Anlamanın yoxlanılması",7,[(7,7,"Sual/mini-test, nəticəyə uyğun izah düzəldilir"),(5,6,"Yoxlama sualları, nəticə istifadə olunmur"),(3,4,"Ötəri formal yoxlama"),(0,2,"Yoxlama yoxdur")],"transcript")]
CRITERIA = [{"id":i,"title":t,"max":m,"bands":[{"min":a,"max":b,"description":d} for a,b,d in bands],"requires":req} for i,t,m,bands,req in DATA]
BY_ID = {c["id"]:c for c in CRITERIA}
def level(score):
    if score is None: return None
    return "Nümunəvi" if score>=90 else "Yaxşı" if score>=75 else "İnkişaf tələb edir" if score>=60 else "Qənaətbəxş deyil"
def summary(rows, final=False):
    key="review_score" if final else "score"
    known=[r for r in rows if type(r.get(key)) is int]
    total=sum(r[key] for r in known)
    possible=sum(BY_ID[r["id"]]["max"] for r in known)
    return {"points":total,"possible":possible,"total":total if len(known)==len(CRITERIA) else None,"level":level(total) if len(known)==len(CRITERIA) else None}
