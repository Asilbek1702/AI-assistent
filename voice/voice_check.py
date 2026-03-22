# voice/voice_check.py
"""
УЛУЧШЕННАЯ система распознавания голоса владельца
- Фильтрация шумов
- Нормализация громкости
- MFCC (Mel-frequency cepstral coefficients)
- DTW (Dynamic Time Warping)
"""

import numpy as np
import scipy.io.wavfile as wavfile
from scipy.signal import butter, filtfilt, correlate
from scipy.fft import fft
from config import OWNER_VOICE_PATH, VOICE_THRESHOLD
import os


# ═══════════════════════════════════════
# ЗАГРУЗКА ОБРАЗЦА
# ═══════════════════════════════════════

def load_owner_voice():
    """Загружает образец голоса владельца"""
    if not os.path.exists(OWNER_VOICE_PATH):
        print("⚠️ Образец голоса владельца не найден!")
        print("📌 Запусти: python setup_voice.py")
        return None, None
    
    try:
        rate, audio = wavfile.read(OWNER_VOICE_PATH)
        return rate, audio.flatten().astype(np.float32)
    except Exception as e:
        print(f"❌ Ошибка загрузки голоса: {e}")
        return None, None


# ═══════════════════════════════════════
# ПРЕДОБРАБОТКА АУДИО
# ═══════════════════════════════════════

def remove_noise(audio, sample_rate):
    """
    Убирает высокочастотный шум с помощью lowpass фильтра
    """
    # Lowpass фильтр (срезаем частоты выше 4000 Hz)
    nyquist = sample_rate / 2
    cutoff = 4000  # Hz
    normal_cutoff = cutoff / nyquist
    
    # Фильтр Баттерворта 5-го порядка
    b, a = butter(5, normal_cutoff, btype='low', analog=False)
    filtered = filtfilt(b, a, audio)
    
    return filtered


def remove_silence(audio, threshold_percentile=10):
    """
    Убирает тишину (части с низкой энергией)
    """
    # Вычисляем энергию сигнала
    energy = np.abs(audio)
    
    # Порог = 10-й перцентиль энергии
    threshold = np.percentile(energy, threshold_percentile)
    
    # Оставляем только участки выше порога
    mask = energy > threshold
    
    if np.sum(mask) == 0:
        return audio  # Если всё тихое, возвращаем как есть
    
    return audio[mask]


def normalize_audio(audio):
    """
    Нормализует громкость аудио к диапазону [-1, 1]
    """
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        return audio / max_val
    return audio


def preprocess_audio(audio, sample_rate):
    """
    🔥 ПОЛНАЯ предобработка аудио:
    1. Убираем шум
    2. Убираем тишину
    3. Нормализуем громкость
    """
    # Убираем шум
    audio = remove_noise(audio, sample_rate)
    
    # Убираем тишину
    audio = remove_silence(audio)
    
    if len(audio) == 0:
        return None
    
    # Нормализуем
    audio = normalize_audio(audio)
    
    return audio


# ═══════════════════════════════════════
# ИЗВЛЕЧЕНИЕ ПРИЗНАКОВ
# ═══════════════════════════════════════

def extract_mfcc_simple(audio, sample_rate, n_mfcc=13):
    """
    Упрощённая версия MFCC (Mel-frequency cepstral coefficients)
    Извлекает спектральные характеристики голоса
    """
    # Разбиваем на окна (frames)
    frame_length = int(0.025 * sample_rate)  # 25ms
    hop_length = int(0.01 * sample_rate)     # 10ms
    
    frames = []
    for i in range(0, len(audio) - frame_length, hop_length):
        frame = audio[i:i + frame_length]
        frames.append(frame)
    
    if len(frames) == 0:
        return None
    
    # Вычисляем FFT для каждого окна
    mfcc_features = []
    for frame in frames:
        # Применяем окно Хэмминга
        windowed = frame * np.hamming(len(frame))
        
        # FFT
        spectrum = np.abs(fft(windowed))
        
        # Берём только первые n_mfcc коэффициентов
        mfcc_features.append(spectrum[:n_mfcc])
    
    # Усредняем по всем окнам
    mfcc_mean = np.mean(mfcc_features, axis=0)
    
    return mfcc_mean


def extract_spectral_features(audio, sample_rate):
    """
    Извлекает спектральные характеристики
    """
    # FFT
    spectrum = np.abs(fft(audio))
    
    # Спектральный центроид (где сосредоточена энергия)
    freqs = np.fft.fftfreq(len(audio), 1/sample_rate)
    spectral_centroid = np.sum(freqs[:len(freqs)//2] * spectrum[:len(spectrum)//2]) / np.sum(spectrum[:len(spectrum)//2])
    
    # Спектральная полоса (разброс частот)
    spectral_bandwidth = np.sqrt(np.sum(((freqs[:len(freqs)//2] - spectral_centroid) ** 2) * spectrum[:len(spectrum)//2]) / np.sum(spectrum[:len(spectrum)//2]))
    
    return {
        'centroid': spectral_centroid,
        'bandwidth': spectral_bandwidth,
        'spectrum': spectrum[:100]  # Первые 100 компонент
    }


# ═══════════════════════════════════════
# МЕТРИКИ СРАВНЕНИЯ
# ═══════════════════════════════════════

def dtw_distance(seq1, seq2):
    """
    Dynamic Time Warping - сравнивает последовательности разной длины
    Возвращает нормализованное расстояние (0 = идентично, 1 = полностью разные)
    """
    n, m = len(seq1), len(seq2)
    
    # Матрица расстояний
    dtw_matrix = np.zeros((n + 1, m + 1))
    dtw_matrix[0, :] = np.inf
    dtw_matrix[:, 0] = np.inf
    dtw_matrix[0, 0] = 0
    
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = abs(seq1[i-1] - seq2[j-1])
            dtw_matrix[i, j] = cost + min(
                dtw_matrix[i-1, j],    # вставка
                dtw_matrix[i, j-1],    # удаление
                dtw_matrix[i-1, j-1]   # замена
            )
    
    # Нормализуем расстояние
    distance = dtw_matrix[n, m] / (n + m)
    
    # Конвертируем в схожесть (0-1)
    similarity = 1.0 / (1.0 + distance)
    
    return similarity


def compare_mfcc(mfcc1, mfcc2):
    """
    Сравнивает MFCC коэффициенты
    """
    if mfcc1 is None or mfcc2 is None:
        return 0.0
    
    # Косинусное сходство
    dot_product = np.dot(mfcc1, mfcc2)
    norm1 = np.linalg.norm(mfcc1)
    norm2 = np.linalg.norm(mfcc2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    similarity = dot_product / (norm1 * norm2)
    return abs(similarity)


def compare_spectral(features1, features2):
    """
    Сравнивает спектральные характеристики
    """
    # Сравниваем центроиды
    centroid_diff = abs(features1['centroid'] - features2['centroid'])
    centroid_similarity = 1.0 / (1.0 + centroid_diff / 1000)  # Нормализуем
    
    # Сравниваем спектры
    spectrum_corr = np.corrcoef(features1['spectrum'], features2['spectrum'])[0, 1]
    spectrum_similarity = abs(spectrum_corr)
    
    # Комбинируем
    return (centroid_similarity * 0.3 + spectrum_similarity * 0.7)


# ═══════════════════════════════════════
# ГЛАВНАЯ ФУНКЦИЯ СРАВНЕНИЯ
# ═══════════════════════════════════════

def compare_voices_advanced(audio1, audio2, sample_rate):
    """
    🔥 БЫСТРАЯ версия сравнения голосов
    """
    # 1. Предобработка
    audio1_clean = preprocess_audio(audio1.copy(), sample_rate)
    audio2_clean = preprocess_audio(audio2.copy(), sample_rate)
    
    if audio1_clean is None or audio2_clean is None:
        print("  ⚠️ Слишком тихий сигнал после фильтрации")
        return 0.0
    
    # Приводим к одной длине
    min_len = min(len(audio1_clean), len(audio2_clean))
    max_len = max(len(audio1_clean), len(audio2_clean))
    
    if max_len > min_len * 2:
        if len(audio1_clean) > len(audio2_clean):
            start = (len(audio1_clean) - min_len) // 2
            audio1_short = audio1_clean[start:start + min_len]
            audio2_short = audio2_clean
        else:
            start = (len(audio2_clean) - min_len) // 2
            audio1_short = audio1_clean
            audio2_short = audio2_clean[start:start + min_len]
    else:
        audio1_short = audio1_clean[:min_len]
        audio2_short = audio2_clean[:min_len]
    
    # ═══════════════════════════════════════
    # 🚀 ТОЛЬКО БЫСТРЫЕ МЕТРИКИ
    # ═══════════════════════════════════════
    
    # МЕТРИКА 1: Корреляция (быстро)
    try:
        correlation = np.corrcoef(audio1_short, audio2_short)[0, 1]
        corr_score = abs(correlation)
    except:
        corr_score = 0.0
    
    # МЕТРИКА 2: Кросс-корреляция (быстро)
    try:
        cross_corr = correlate(audio1_short, audio2_short, mode='valid')
        cross_corr_score = np.max(cross_corr) / (np.linalg.norm(audio1_short) * np.linalg.norm(audio2_short))
        cross_corr_score = abs(cross_corr_score)
    except:
        cross_corr_score = 0.0
    
    # МЕТРИКА 3: DTW упрощённый (сэмплируем больше для скорости)
    try:
        # 🚀 Берём каждый 50-й элемент вместо 10-го = 5x быстрее!
        audio1_sampled = audio1_clean[::50]
        audio2_sampled = audio2_clean[::50]
        dtw_score = dtw_distance(audio1_sampled, audio2_sampled)
    except:
        dtw_score = 0.0
    
    # ═══════════════════════════════════════
    # КОМБИНИРОВАННАЯ ОЦЕНКА (3 метрики вместо 5)
    # ═══════════════════════════════════════
    final_score = (
        corr_score * 0.25 +       # 25%
        cross_corr_score * 0.25 + # 25%
        dtw_score * 0.50          # 50% (главная)
    )
    
    # Выводим только главные метрики
    print(f"  📊 Корреляция: {corr_score:.2%}")
    print(f"  📊 Кросс-корр: {cross_corr_score:.2%}")
    print(f"  📊 DTW: {dtw_score:.2%}")
    
    return final_score


# ═══════════════════════════════════════
# ОСНОВНАЯ ФУНКЦИЯ ПРОВЕРКИ
# ═══════════════════════════════════════

def verify_owner(current_audio):
    """
    Проверяет, является ли говорящий владельцем
    Возвращает: (bool, float) - (подтверждён, коэффициент схожести)
    """
    sample_rate_owner, owner_voice = load_owner_voice()
    
    if owner_voice is None:
        print("⚠️ Невозможно проверить владельца")
        print("📌 Сначала запусти: python setup_voice.py")
        return False, 0.0
    
    # Преобразуем текущее аудио
    current_audio = current_audio.flatten().astype(np.float32)
    
    # Предполагаем, что sample rate одинаковый (он одинаковый, т.к. используем один микрофон)
    sample_rate = sample_rate_owner
    
    # Сравниваем ПРОДВИНУТЫМ алгоритмом
    similarity = compare_voices_advanced(owner_voice, current_audio, sample_rate)
    
    print(f"🔍 Итоговая схожесть: {similarity:.2%} (порог: {VOICE_THRESHOLD:.0%})")
    
    if similarity >= VOICE_THRESHOLD:
        print("✅ Владелец подтверждён")
        return True, similarity
    else:
        print("❌ Голос не распознан")
        return False, similarity