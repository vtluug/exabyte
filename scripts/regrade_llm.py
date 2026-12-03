#!/usr/bin/env python3
"""Regrade the LLM prompt around base models and real model families."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, trim_desc  # noqa: E402

REMOVE = {
    "ChatGPT", "ChatGPT Astra", "ChatGPT Luna",
    "Claude Fable", "Claude Mythos",
    "DeepSeek Flash", "DeepSeek Pro",
    "Gemini Neon", "Gemini Carbon", "Gemini Hydrogen", "Gemini Argon",
}

TIERS = {
    "Claude": 1, "Gemini": 1, "GPT-3.5": 1, "GPT-4": 1, "Llama": 1,
    "Mistral": 1, "Qwen": 1, "DeepSeek": 1,
    "Claude Haiku": 2, "Claude Opus": 2, "Claude Sonnet": 2,
    "Gemini Flash": 2, "Gemini Pro": 2, "Gemini Ultra": 2, "Gemini Nano": 2,
    "Grok": 2, "Mixtral": 2, "GPT-4o": 2, "GPT-5": 2,
    "OpenAI o1": 2, "OpenAI o3": 2, "Command R": 2, "Phi": 2, "Gemma": 2,
    "Falcon": 3, "Jurassic": 3, "LaMDA": 3, "PaLM": 3, "Titan": 3,
    "Yi": 3, "GLM": 3, "Kimi": 3, "Ernie": 3, "Nova": 3, "DeepSeek-R1": 3,
    "BLOOM": 4, "Aya": 4, "DBRX": 4, "Jamba": 4, "OLMo": 4,
}

NEW = [
    {"name": "GPT-2", "aliases": [], "tier": 3, "desc": "GPT-2 is OpenAI's 2019 language model, notable for its staged release and text generation quality.", "wiki": "GPT-2"},
    {"name": "Gopher", "aliases": ["DeepMind Gopher"], "tier": 3, "desc": "Gopher is a 280-billion-parameter language model from DeepMind.", "wiki": "Gopher (language model)"},
    {"name": "Chinchilla", "aliases": ["DeepMind Chinchilla"], "tier": 3, "desc": "Chinchilla is a DeepMind language model that showed the value of training on more data relative to parameter count.", "wiki": "Chinchilla (language model)"},
    {"name": "Megatron-Turing NLG", "aliases": ["MT-NLG"], "tier": 3, "desc": "Megatron-Turing NLG is a large Microsoft and Nvidia language model from 2021.", "wiki": "Megatron-Turing NLG"},
    {"name": "Galactica", "aliases": ["Meta Galactica"], "tier": 3, "desc": "Galactica is a Meta language model trained on scientific literature.", "wiki": "Galactica (language model)"},
    {"name": "Minerva", "aliases": ["Google Minerva"], "tier": 3, "desc": "Minerva is a Google language model specialized for mathematical reasoning.", "wiki": "Minerva (language model)"},
    {"name": "GPT-Neo", "aliases": ["EleutherAI GPT-Neo"], "tier": 4, "desc": "GPT-Neo is an open-source GPT-style model from EleutherAI.", "wiki": "GPT-Neo"},
    {"name": "GPT-J", "aliases": ["GPT-J-6B", "EleutherAI GPT-J"], "tier": 4, "desc": "GPT-J is a 6-billion-parameter open language model from EleutherAI.", "wiki": "GPT-J"},
    {"name": "GPT-NeoX", "aliases": ["GPT-NeoX-20B"], "tier": 4, "desc": "GPT-NeoX is EleutherAI's 20-billion-parameter open language model.", "wiki": "GPT-NeoX"},
    {"name": "OPT", "aliases": ["Meta OPT"], "tier": 4, "desc": "OPT is Meta's family of open pre-trained transformer language models.", "wiki": "OPT (language model)"},
    {"name": "StarCoder", "aliases": ["BigCode StarCoder"], "tier": 4, "desc": "StarCoder is an open code-generation language model from BigCode.", "wiki": "StarCoder"},
    {"name": "CodeLlama", "aliases": ["Code Llama"], "tier": 4, "desc": "CodeLlama is Meta's code-focused family of Llama models.", "wiki": "CodeLlama"},
    {"name": "Vicuna", "aliases": ["Vicuna-13B"], "tier": 4, "desc": "Vicuna is an open chatbot model fine-tuned from Llama.", "wiki": "Vicuna (language model)"},
    {"name": "Alpaca", "aliases": ["Stanford Alpaca"], "tier": 4, "desc": "Alpaca is a Stanford instruction-tuned Llama model.", "wiki": "Alpaca (language model)"},
    {"name": "WizardLM", "aliases": ["Wizard LM"], "tier": 4, "desc": "WizardLM is a family of instruction-tuned open language models from Microsoft.", "wiki": "WizardLM"},
    {"name": "Zephyr", "aliases": ["HuggingFace Zephyr"], "tier": 4, "desc": "Zephyr is an open instruction-tuned language model from Hugging Face.", "wiki": "Zephyr (language model)"},
    {"name": "TinyLlama", "aliases": ["Tiny Llama"], "tier": 4, "desc": "TinyLlama is a compact 1.1-billion-parameter open language model.", "wiki": "TinyLlama"},
    {"name": "Granite", "aliases": ["IBM Granite"], "tier": 4, "desc": "Granite is IBM's family of enterprise-focused language models.", "wiki": "IBM Granite"},
    {"name": "Nemotron", "aliases": ["Nvidia Nemotron"], "tier": 4, "desc": "Nemotron is Nvidia's family of open language models.", "wiki": "Nvidia Nemotron"},
    {"name": "LFM", "aliases": ["Liquid Foundation Models", "Liquid AI LFM"], "tier": 5, "desc": "LFM is Liquid AI's family of efficient foundation models built for edge and on-device use.", "url": "https://www.liquid.ai/models"},
    {"name": "LFM2", "aliases": ["Liquid LFM2"], "tier": 5, "desc": "LFM2 is the second generation of Liquid AI's efficient foundation models.", "url": "https://www.liquid.ai/models"},
    {"name": "LFM2-VL", "aliases": ["LFM2 VL"], "tier": 6, "desc": "LFM2-VL is Liquid AI's vision-language variant of LFM2.", "url": "https://www.liquid.ai/models"},
    {"name": "RWKV", "aliases": ["Receptance Weighted Key Value"], "tier": 5, "desc": "RWKV is a recurrent language-model architecture that combines transformer-like training with RNN-style inference.", "url": "https://www.rwkv.com/"},
    {"name": "Mamba", "aliases": ["Mamba SSM"], "tier": 5, "desc": "Mamba is a selective state-space model architecture positioned as an alternative to transformers.", "url": "https://github.com/state-spaces/mamba"},
    {"name": "Zamba", "aliases": ["Zyphra Zamba"], "tier": 5, "desc": "Zamba is a hybrid Mamba and transformer language model from Zyphra.", "url": "https://zyphra.com/"},
    {"name": "RecurrentGemma", "aliases": ["Recurrent Gemma"], "tier": 5, "desc": "RecurrentGemma is a Google model combining recurrent layers with Gemma-style training.", "url": "https://deepmind.google/models/gemma/recurrentgemma/"},
    {"name": "SmolLM", "aliases": ["Smol LM"], "tier": 5, "desc": "SmolLM is Hugging Face's family of small, efficient language models.", "url": "https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B"},
    {"name": "SmolLM2", "aliases": ["Smol LM2"], "tier": 5, "desc": "SmolLM2 is the second generation of Hugging Face's small language models.", "url": "https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B"},
    {"name": "Pythia", "aliases": ["EleutherAI Pythia"], "tier": 5, "desc": "Pythia is EleutherAI's suite of small open language models for interpretability research.", "url": "https://huggingface.co/EleutherAI/pythia-12b"},
    {"name": "RedPajama", "aliases": ["Red Pajama"], "tier": 5, "desc": "RedPajama is an open model family and dataset effort from Together AI.", "url": "https://www.together.ai/models/redpajama"},
    {"name": "OpenLLaMA", "aliases": ["Open LLaMA"], "tier": 5, "desc": "OpenLLaMA is an open reproduction of the Llama model family.", "url": "https://github.com/openlm-research/open_llama"},
    {"name": "Cerebras-GPT", "aliases": ["Cerebras GPT"], "tier": 5, "desc": "Cerebras-GPT is a family of open language models trained by Cerebras.", "url": "https://huggingface.co/cerebras/Cerebras-GPT-13B"},
    {"name": "Jais", "aliases": ["Jais Arabic LLM"], "tier": 5, "desc": "Jais is an Arabic-English language model from G42 and MBZUAI.", "url": "https://www.jais.ai/"},
    {"name": "Baichuan", "aliases": ["Baichuan AI"], "tier": 5, "desc": "Baichuan is a Chinese family of open language models.", "url": "https://www.baichuan-ai.com/"},
    {"name": "InternLM", "aliases": ["Intern LM"], "tier": 5, "desc": "InternLM is a Chinese family of open language models from Shanghai AI Laboratory.", "url": "https://internlm.intern-ai.org.cn/"},
    {"name": "MiniMax", "aliases": ["MiniMax LLM"], "tier": 5, "desc": "MiniMax is a Chinese AI company with its own large language models.", "url": "https://www.minimax.io/"},
    {"name": "Step", "aliases": ["StepFun", "Step LLM"], "tier": 5, "desc": "Step is a family of language models from StepFun.", "url": "https://stepfun.com/"},
    {"name": "Hunyuan", "aliases": ["Tencent Hunyuan"], "tier": 5, "desc": "Hunyuan is Tencent's family of large language models.", "url": "https://hunyuan.tencent.com/"},
    {"name": "SenseNova", "aliases": ["SenseTime SenseNova"], "tier": 5, "desc": "SenseNova is SenseTime's family of large language models.", "url": "https://www.sensetime.com/en"},
    {"name": "Spark", "aliases": ["iFlytek Spark", "Xinghuo"], "tier": 5, "desc": "Spark is iFlytek's family of Chinese large language models.", "url": "https://xinghuo.xfyun.cn/"},
    {"name": "Skywork", "aliases": ["Skywork AI"], "tier": 5, "desc": "Skywork is a family of Chinese open language models.", "url": "https://skywork.ai/"},
    {"name": "Doubao", "aliases": ["ByteDance Doubao"], "tier": 5, "desc": "Doubao is ByteDance's family of large language models.", "url": "https://www.volcengine.com/product/doubao"},
    {"name": "OpenChat", "aliases": ["Open Chat"], "tier": 5, "desc": "OpenChat is an open-source family of instruction-tuned language models.", "url": "https://github.com/imoneoi/openchat"},
    {"name": "Starling", "aliases": ["Starling LM"], "tier": 5, "desc": "Starling is a family of open language models from Berkeley AI Research.", "url": "https://starling.cs.berkeley.edu/"},
    {"name": "Platypus", "aliases": ["Platypus LLM"], "tier": 5, "desc": "Platypus is a family of fine-tuned open language models focused on efficient training.", "url": "https://github.com/arielnlee/Platypus"},
    {"name": "CodeGen", "aliases": ["Salesforce CodeGen"], "tier": 5, "desc": "CodeGen is Salesforce's family of open code-generation language models.", "url": "https://github.com/salesforce/CodeGen"},
    {"name": "SantaCoder", "aliases": ["Santa Coder"], "tier": 5, "desc": "SantaCoder is a compact open code-generation model from BigCode.", "url": "https://huggingface.co/bigcode/santacoder"},
    {"name": "Hymba", "aliases": ["Nvidia Hymba"], "tier": 6, "desc": "Hymba is a Nvidia hybrid-head language model architecture.", "url": "https://github.com/NVlabs/hymba"},
    {"name": "Hyena", "aliases": ["Hyena Hierarchy"], "tier": 6, "desc": "Hyena is a long-convolution architecture proposed as a transformer alternative.", "url": "https://github.com/HazyResearch/hyena-dna"},
    {"name": "RetNet", "aliases": ["Retentive Network"], "tier": 6, "desc": "RetNet is Microsoft's retentive network architecture for language modeling.", "url": "https://github.com/microsoft/unilm/tree/master/retnet"},
    {"name": "xLSTM", "aliases": ["Extended LSTM"], "tier": 6, "desc": "xLSTM is a modern extended LSTM architecture for sequence modeling.", "url": "https://github.com/NX-AI/xlstm"},
    {"name": "Griffin", "aliases": ["Google Griffin"], "tier": 6, "desc": "Griffin is a Google hybrid recurrent and attention model architecture.", "url": "https://github.com/google-deepmind/griffin"},
    {"name": "Salamandra", "aliases": ["BSC Salamandra"], "tier": 6, "desc": "Salamandra is a family of open multilingual language models from BSC.", "url": "https://huggingface.co/BSC-LT/salamandra-7b"},
    {"name": "EuroLLM", "aliases": ["Euro LLM"], "tier": 6, "desc": "EuroLLM is a European project building open multilingual language models.", "url": "https://eurollm.eu/"},
    {"name": "Teuken", "aliases": ["Teuken-7B"], "tier": 6, "desc": "Teuken is a European multilingual language model from the OpenGPT-X project.", "url": "https://huggingface.co/occiglot/occiglot-7b-eu5"},
    {"name": "Apertus", "aliases": ["Apertus LLM"], "tier": 6, "desc": "Apertus is a European open multilingual language model project.", "url": "https://apertus.ai/"},
]


def main():
    path = ROOT / "data" / "questions.json"
    data = json.loads(path.read_text())
    q = next(x for x in data["questions"] if x["id"] == "llm")
    q["prompt"] = "Name an LLM base model or family"
    q["short"] = "LLM base model or family"

    kept = []
    for a in q["answers"]:
        if a["name"] in REMOVE:
            continue
        tier = TIERS.get(a["name"], a.get("tier", 4))
        a["tier"] = tier
        a["points"] = TIER_POINTS[tier]
        a["trap"] = False
        kept.append(a)

    keys = {norm(a["name"]) for a in kept}
    for a in kept:
        keys.update(norm(x) for x in a.get("aliases", []))

    for e in NEW:
        key = norm(e["name"])
        if key in keys:
            continue
        aliases = []
        for alias in e.get("aliases", []):
            k = norm(alias)
            if k and k != key and k not in keys:
                aliases.append(alias)
        tier = max(1, min(6, e["tier"]))
        kept.append({
            "name": e["name"],
            "aliases": aliases,
            "tier": tier,
            "trap": False,
            "desc": trim_desc(e.get("desc", "")),
            "wiki": e.get("wiki"),
            "url": e.get("url"),
            "views": 0,
            "page_title": None,
            "source": "manual regrade",
            "points": TIER_POINTS[tier],
            "manual_tier": True,
        })
        keys.add(key)
        keys.update(norm(x) for x in aliases)

    kept.sort(key=lambda a: (a["tier"], a["name"].lower()))
    for i, a in enumerate(kept, 1):
        a["id"] = f"llm-{i}"
    q["answers"] = kept
    q["invalid"] = [
        {"match": ["llm", "ai", "model", "openai", "anthropic", "google", "meta", "microsoft", "chatbot", "chatgpt", "chat gpt", "transformer", "neural network"], "message": "That is not a specific LLM base model or family."}
    ]
    data["meta"]["answerCount"] = sum(len(x["answers"]) for x in data["questions"])
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    counts = {t: sum(1 for a in kept if a["tier"] == t) for t in range(1, 7)}
    print(f"llm: {len(kept)} answers; tiers {counts}")


if __name__ == "__main__":
    main()
