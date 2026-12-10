#!/usr/bin/env python3
"""LUMI V9 LAB ONLY: WakeNet10 pt 'Olá ESP' with ESP-SR 2.6.2.

Never flash this build without matching assets, full validated 16 MB rollback,
and device-specific OTA partition check. No code change to the stable V8.5 branch.
"""
from pathlib import Path
import json

BOARD=Path("main/boards/waveshare/esp32-s3-touch-lcd-1.54/config.json")
AFE=Path("main/audio/engines/afe_audio_engine.cc")
COMPONENT=Path("main/idf_component.yml")
BUILDER=Path("scripts/build.py")

def once(text,old,new,path):
    assert text.count(old)==1, f"Unexpected layout in {path}: {old[:80]}"
    return text.replace(old,new)

def patch(repo:Path):
    config_path=repo/BOARD
    config=json.loads(config_path.read_text(encoding="utf-8"))
    assert config["type"]=="esp32-s3-touch-lcd-1.54" and len(config["builds"])==1
    opts=config["builds"][0]["sdkconfig_append"]
    assert "CONFIG_USE_DEVICE_AEC=y" in opts
    opts.remove("CONFIG_USE_DEVICE_AEC=y")
    # Keep RAW microphone uplink when speaking; WakeNet alone requires AFE creation.
    # This is intentionally NOT the V8.5 raw-only startup escape hatch.
    opts+=["CONFIG_USE_DEVICE_AEC=n","CONFIG_USE_AUDIO_PROCESSOR=n"]
    assert len(opts)==len(set(opts))
    config_path.write_text(json.dumps(config,indent=4,ensure_ascii=False)+"\n",encoding="utf-8")

    p=repo/COMPONENT
    src=p.read_text(encoding="utf-8")
    src=once(src,"espressif/esp-sr: ==2.4.7","espressif/esp-sr: ==2.6.2",p)
    p.write_text(src,encoding="utf-8")

    p=repo/BUILDER
    src=p.read_text(encoding="utf-8")
    src=once(src,'_WAKE_WORD_MODEL_PATTERN = re.compile(r"^wn9[sl]?_[a-z0-9_]+$")',
             '_WAKE_WORD_MODEL_PATTERN = re.compile(r"^wn(?:9[sl]?|10)_[a-z0-9_]+$")',p)
    p.write_text(src,encoding="utf-8")

    p=repo/AFE
    src=p.read_text(encoding="utf-8")
    src=once(src,'    if (models_list == nullptr) {',
'''    ESP_LOGI(TAG, "LUMI_V9_DIAG stage=before_model_init internal_free=%u internal_largest=%u psram_free=%u",
             (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL),
             (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL),
             (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));
    if (models_list == nullptr) {''',p)
    src=once(src,'    char* wakenet_model_name = nullptr;',
'''    ESP_LOGI(TAG, "LUMI_V9_DIAG stage=after_model_init models=%d",
             models_ == nullptr ? -1 : models_->num);
    // Do not silently use older mixed WakeNet models from the DESK's previous assets.
    if (models_ == nullptr || models_->num <= 0) {
        ESP_LOGE(TAG, "LUMI_V9_DIAG no model assets; refuse AFE init");
        return false;
    }
    int pt_wake_count=0, other_wake_count=0;
    for (int i=0; i<models_->num; ++i) {
        const char* m=models_->model_name[i];
        if (m && strncmp(m, ESP_WN_PREFIX, strlen(ESP_WN_PREFIX)) == 0) {
            if (strcmp(m,"wn10_pt_olaesp")==0) ++pt_wake_count;
            else ++other_wake_count;
        }
    }
    if (pt_wake_count != 1 || other_wake_count != 0) {
        ESP_LOGE(TAG, "LUMI_V9_DIAG unexpected wake assets: pt=%d other=%d, no AFE",
                 pt_wake_count, other_wake_count);
        return false;
    }
    ESP_LOGI(TAG, "LUMI_V9_DIAG stage=validated_model_name; asset version/hash still requires offline verification");

    char* wakenet_model_name = nullptr;''',p)
    src=once(src,'    afe_iface_ = esp_afe_handle_from_config(afe_config);',
'''    ESP_LOGI(TAG, "LUMI_V9_DIAG stage=before_afe_handle");
    afe_iface_ = esp_afe_handle_from_config(afe_config);
    ESP_LOGI(TAG, "LUMI_V9_DIAG stage=after_afe_handle iface=%p internal_largest=%u",
             (const void*)afe_iface_, (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL));''',p)
    src=once(src,'        afe_data_ = afe_iface_->create_from_config(afe_config);',
'''        ESP_LOGI(TAG, "LUMI_V9_DIAG stage=before_afe_create");
        afe_data_ = afe_iface_->create_from_config(afe_config);
        ESP_LOGI(TAG, "LUMI_V9_DIAG stage=after_afe_create data=%p psram_free=%u",
                 (void*)afe_data_, (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));''',p)
    p.write_text(src,encoding="utf-8")

    print("V9 LAB: WakeNet10 Portuguese, ESP-SR pinned 2.6.2, AFE diagnostic checkpoints.")
    print("Never flash application alone over old V8.5 assets.")

if __name__=="__main__":
    import sys
    if len(sys.argv)!=2: raise SystemExit("usage: patch_v9_wakenet_diagnostics.py SOURCE_REPO")
    patch(Path(sys.argv[1]))
