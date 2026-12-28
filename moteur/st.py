# Voix Supertonic 3 (locale, 44,1 kHz) : say(texte, voix 0-4 féminines / 5-9 masculines, vitesse). Balises <breath> <sigh> <laugh>
import sherpa_onnx as s,numpy as np,glob,os
D='voix/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
_t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(D+'duration_predictor.int8.onnx',D+'text_encoder.int8.onnx',D+'vector_estimator.int8.onnx',D+'vocoder.int8.onnx',D+'tts.json',D+'unicode_indexer.bin',D+'voice.bin'),num_threads=2)))
def say(tx,sid=1,sp=1.,steps=16):
    g=s.GenerationConfig();g.sid=sid;g.speed=sp;g.num_steps=steps;g.extra['lang']='fr';a=_t.generate(tx,g);return np.array(a.samples,dtype=np.float32),a.sample_rate
