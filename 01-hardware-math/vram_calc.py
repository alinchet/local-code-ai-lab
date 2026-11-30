from dataclasses import dataclass


@dataclass
class ModelSpec:
    name: str
    params_b: float       # Milliards de paramètres
    layers: int           # num_hidden_layers (config.json)
    kv_heads: int         # num_key_value_heads (GQA)
    head_dim: int         # hidden_size / num_attention_heads
    bytes_per_param: float  # ~0.58 pour Q4/AWQ, 1.05 pour FP8, 2.0 pour FP16


MODELS = [
    ModelSpec("Qwen2.5-Coder-7B (Q4 - Local 1080)", 7.6, 28, 4, 128, 0.58),
    ModelSpec("Qwen2.5-Coder-32B (AWQ 4-bit)", 32.5, 64, 8, 128, 0.58),
    ModelSpec("Qwen2.5-Coder-32B (FP8)", 32.5, 64, 8, 128, 1.05),
    ModelSpec("Qwen2.5-72B (AWQ 4-bit)", 72.7, 80, 8, 128, 0.58),
]


def estimate_vram_gb(
    spec: ModelSpec,
    concurrent_reqs: int,
    ctx_tokens: int,
    shared_prefix_tokens: int = 0,
    kv_bytes: int = 2,  # FP16 = 2 bytes, FP8 KV = 1 byte
    overhead_gb: float = 1.8,
) -> tuple[float, float, float]:
    weights_gb = spec.params_b * spec.bytes_per_param

    # Bytes par token dans le KV cache (2 pour K et V)
    bytes_per_token = 2 * spec.layers * spec.kv_heads * spec.head_dim * kv_bytes

    # Le préfixe partagé (fichier .md + doc DSL) n'est stocké qu'une fois grâce au Prefix Caching
    unique_tokens_per_req = max(0, ctx_tokens - shared_prefix_tokens)
    total_kv_tokens = shared_prefix_tokens + (concurrent_reqs * unique_tokens_per_req)
    kv_cache_gb = (total_kv_tokens * bytes_per_token) / (1024**3)

    total_gb = weights_gb + kv_cache_gb + overhead_gb
    return weights_gb, kv_cache_gb, total_gb


def print_scenario(title: str, concurrent_reqs: int, ctx: int, shared_prefix: int):
    print(f"\n=== {title} (concurrence={concurrent_reqs}, ctx={ctx}, prefix_partage={shared_prefix}) ===")
    print(f"{'Modèle':<36} | {'Poids':>7} | {'KV Cache':>8} | {'TOTAL VRAM':>10}")
    print("-" * 72)
    for m in MODELS:
        w, kv, tot = estimate_vram_gb(m, concurrent_reqs, ctx, shared_prefix)
        print(f"{m.name:<36} | {w:5.1f}Go | {kv:6.1f}Go | {tot:8.1f}Go")


if __name__ == "__main__":
    print_scenario("1. Test Local (GTX 1080 - 8 Go)", concurrent_reqs=1, ctx=8192, shared_prefix=0)
    print_scenario("2. PME 40 devs actifs SANS Prefix Caching (pic 8 req simultanées)", concurrent_reqs=8, ctx=32768, shared_prefix=0)
    print_scenario("3. PME 40 devs actifs AVEC Prefix Caching (16k doc/md partagée)", concurrent_reqs=8, ctx=32768, shared_prefix=16384)