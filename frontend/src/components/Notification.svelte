<script lang="ts">
  /**
   * Notification コンポーネント (T056)
   * @smui/snackbar で成功/エラーメッセージを表示
   */
  import Snackbar, { Label, Actions } from '@smui/snackbar';
  import IconButton from '@smui/icon-button';

  interface Props {
    message: string;
    type?: 'success' | 'error';
    open?: boolean;
    onClose?: () => void;
  }

  let {
    message = '',
    type = 'success',
    open = false,
    onClose = () => {},
  }: Props = $props();

  let snackbar: Snackbar;

  $effect(() => {
    if (open && snackbar) {
      snackbar.open();
    }
  });
</script>

<Snackbar bind:this={snackbar} onclosed={onClose}>
  <Label>{message}</Label>
  <Actions>
    <IconButton class="material-icons" title="閉じる">close</IconButton>
  </Actions>
</Snackbar>

<style>
  :global(.mdc-snackbar--open .mdc-snackbar__surface) {
    background-color: var(--snackbar-bg, #323232);
  }
</style>
