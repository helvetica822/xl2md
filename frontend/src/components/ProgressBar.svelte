<script lang="ts">
  /**
   * ProgressBar コンポーネント (T055)
   * @smui/linear-progress でアップロード進捗を表示
   */
  import LinearProgress from '@smui/linear-progress';

  interface Props {
    progress: number;       // 0-100
    converting?: boolean;   // 変換中インジケーター（不確定）
    visible?: boolean;
  }

  let { progress = 0, converting = false, visible = false }: Props = $props();

  // 0-1 スケールに変換
  let normalizedProgress = $derived(progress / 100);
</script>

{#if visible}
  <div class="progress-container">
    {#if converting}
      <p class="progress-label">変換中...</p>
      <LinearProgress indeterminate />
    {:else}
      <p class="progress-label">アップロード中... {progress}%</p>
      <LinearProgress progress={normalizedProgress} />
    {/if}
  </div>
{/if}

<style>
  .progress-container {
    width: 100%;
    margin: 1rem 0;
  }

  .progress-label {
    font-size: 0.85rem;
    color: #555;
    margin-bottom: 0.4rem;
  }
</style>
