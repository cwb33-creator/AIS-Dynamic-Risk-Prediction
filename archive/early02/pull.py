from source import *
q('M',m+"""select w.stay_id id,p.anchor_year_group grp,extract(epoch from e.outtime-w.intime)/60 ed,
exists(select 1 from mimiciv_ed.diagnosis d where d.stay_id=e.stay_id and d.subject_id=e.subject_id and upper(replace(trim(d.icd_code),'.',''))~'^(I63|433[012389]1$|434[019]1$)') ais,
exists(select 1 from mimiciv_ed.diagnosis d where d.stay_id=e.stay_id and d.subject_id=e.subject_id and upper(trim(d.icd_code))~'^(I6[012]|43[012])') bleed
from w join mimiciv_hosp.patients p using(subject_id) left join mimiciv_ed.edstays e using(subject_id,hadm_id)""",'ed')
q('M',m+"""select w.stay_id id,extract(epoch from r.charttime-w.intime)/60 t,extract(epoch from r.storetime-w.intime)/60 st,r.text from w join mimiciv_note.radiology r using(subject_id,hadm_id)
where r.charttime between least(w.admittime,coalesce((select min(e.intime) from mimiciv_ed.edstays e where e.hadm_id=w.hadm_id and e.subject_id=w.subject_id),w.admittime)) and least(w.outtime,w.intime+interval '48 hours') and r.text~*'head|brain|cerebr|infarct|stroke|intracran|ischem|diffusion|mca|pons|thalam'""",'rad')
