import string
from enum import Enum
from nltk.picklesec import AllowlistUnpickler
from nltk.tokenize.treebank import TreebankWordTokenizer
from pathlib import Path
from collections import defaultdict

# This is an approach for emotion analysis for the german language
# created by phuszár


# Constants
datafolder = Path('data/')

# Globals referenced by data/german.pickle. Since nltk 3.10 nltk.data.load()
# rejects every pickled global, so the tokenizer is loaded through the
# allowlisting unpickler, which only reconstructs these known classes.
_TOKENIZER_GLOBALS = [
    ('builtins', 'int'),
    ('builtins', 'set'),
    ('collections', 'defaultdict'),
    ('nltk.tokenize.punkt', 'PunktLanguageVars'),
    ('nltk.tokenize.punkt', 'PunktParameters'),
    ('nltk.tokenize.punkt', 'PunktSentenceTokenizer'),
    ('nltk.tokenize.punkt', 'PunktToken'),
]
_tokenizer = None


def load_tokenizer():
    global _tokenizer
    if _tokenizer is None:
        with open(datafolder / 'german.pickle', 'rb') as f:
            _tokenizer = AllowlistUnpickler(f, allowed_globals=_TOKENIZER_GLOBALS).load()
    return _tokenizer


class emotions(Enum):
    Ekel = 'Ekel.txt'
    Freude = 'Freude.txt'
    Furcht = 'Furcht.txt'
    Trauer = 'Trauer.txt'
    Ueberraschung = 'Ueberraschung.txt'
    Verachtung = 'Verachtung.txt'
    Wut = 'Wut.txt'


def treebank_tokenizer(sentence):
    tokenizer = load_tokenizer()
    treebank_word_tokenize = TreebankWordTokenizer().tokenize
    tokens = []
    for s in tokenizer.tokenize(sentence):
        tokens.extend([token for token in treebank_word_tokenize(s)])
    tokens = [''.join(i for i in s if i not in string.punctuation)
              for s in tokens]
    tokens = list(filter(None, tokens))
    return tokens


def stopword_filter(query):
    file_to_open = datafolder / 'stopWords.txt'
    with open(file_to_open, 'r', encoding='utf-8') as f:
        stopWords = [''.join(treebank_tokenizer(t))
                     for t in f]
        for i, s in enumerate(stopWords):
            stopWords[i] = s.strip()
    return list(filter(None, [''.join(q for q in t if t not in stopWords)
                              for t in query]))


def prozent(dict):
    # Convert from count to prozent ratio
    sum = 0
    for value in dict.values():
        sum += value
    for key, value in dict.items():
        dict[key] = round((100 / sum) * value, 2)
    if not dict:
        dict['Neutral'] = 0.0
        return dict
    return dict


def emotion_analysis(query):
    emotions_d = defaultdict(int)
    tokens = treebank_tokenizer(query)
    swFiltered = stopword_filter(tokens)
    for emo in emotions:
        file_to_open = datafolder / emo.value
        with open(file_to_open, 'r', encoding='utf-8') as file:
            emoList = [''.join(treebank_tokenizer(t))
                       for t in file]
            # delete duplicates happend due stemming
            emoList = list(dict.fromkeys(emoList))
            for sw in swFiltered:
                if sw in emoList:
                    # Sum and normalize by the Dictionary Size
                    emotions_d[emo.name] += 1 * (1 / len(emoList))
    return prozent(dict(emotions_d))


if __name__ == '__main__':
    print("Use Test in Commentary or call emotion_analysis(<query>)")
    # testQuery = "Jede gute Sache im Leben, jeder Sieg der Liebe über den Hass, der Gerechtigkeit über die Ungerechtigkeit, der Gleichheit und Brüderlichkeit über die Ausbeutung, der Eintracht über die Zwietracht, gibt Zeugnis für die Auferstehung in unserem Leben."
    # print(emotion_analysis(testQuery))
