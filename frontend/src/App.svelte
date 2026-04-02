<script lang="ts">
  /**
   * メインアプリケーションコンポーネント (T057)
   * UploadState管理: idle → uploading → converting → completed/error
   */
  import Card, { Content } from '@smui/card';
  import Button, { Label } from '@smui/button';
  import FileUpload from './components/FileUpload.svelte';
  import ProgressBar from './components/ProgressBar.svelte';
  import Notification from './components/Notification.svelte';
  import { convertExcel, downloadBlob } from './lib/api';
  import type { UploadState, APIError } from './lib/types';

  let uploadState = $state<UploadState>({ status: 'idle' });
  let selectedFile = $state<File | null>(null);
  let notificationOpen = $state(false);
  let notificationMessage = $state('');
  let notificationType = $state<'success' | 'error'>('success');

  function handleFileSelect(file: File): void {
    selectedFile = file;
    uploadState = { status: 'idle' };
  }

  async function handleConvert(): Promise<void> {
    if (!selectedFile) return;

    // アップロード開始
    uploadState = { status: 'uploading', progress: 0 };

    try {
      const blob = await convertExcel(selectedFile, (percent) => {
        if (uploadState.status === 'uploading') {
          uploadState = { status: 'uploading', progress: percent };
        }
        // 100%になったら変換中に切り替え
        if (percent >= 100) {
          uploadState = { status: 'converting' };
        }
      });

      // 完了
      const mdFilename = selectedFile.name.replace(/\.xlsx$/i, '.md');
      uploadState = { status: 'completed', filename: mdFilename, blob };

      // 自動ダウンロード
      downloadBlob(blob, mdFilename);

      showNotification('変換が完了しました！ファイルをダウンロードしています。', 'success');

    } catch (err) {
      const apiError = err as APIError;
      uploadState = { status: 'error', error: apiError };
      showNotification(apiError.error || '変換中にエラーが発生しました', 'error');
    }
  }

  function handleReset(): void {
    selectedFile = null;
    uploadState = { status: 'idle' };
  }

  function handleDownloadAgain(): void {
    if (uploadState.status === 'completed') {
      downloadBlob(uploadState.blob, uploadState.filename);
    }
  }

  function showNotification(message: string, type: 'success' | 'error'): void {
    notificationMessage = message;
    notificationType = type;
    notificationOpen = true;
  }

  let isConverting = $derived(
    uploadState.status === 'uploading' || uploadState.status === 'converting'
  );

  let uploadProgress = $derived(
    uploadState.status === 'uploading' ? uploadState.progress : 0
  );
</script>

<main>
  <div class="app-container">
    <h1 class="app-title">xl2md</h1>
    <p class="app-subtitle">ExcelファイルをMarkdownに変換</p>

    <Card>
      <Content>
        <FileUpload
          onFileSelect={handleFileSelect}
          disabled={isConverting}
          selectedFileName={selectedFile?.name ?? ''}
        />

        <ProgressBar
          progress={uploadProgress}
          converting={uploadState.status === 'converting'}
          visible={isConverting}
        />

        {#if uploadState.status === 'error'}
          <div class="error-message">
            <p>エラー: {uploadState.error.error}</p>
          </div>
        {/if}

        {#if uploadState.status === 'completed'}
          <div class="success-actions">
            <p class="success-message">✓ 変換完了: {uploadState.filename}</p>
            <Button variant="outlined" onclick={handleDownloadAgain}>
              <Label>もう一度ダウンロード</Label>
            </Button>
          </div>
        {/if}

        <div class="action-buttons">
          <Button
            variant="raised"
            onclick={handleConvert}
            disabled={!selectedFile || isConverting}
          >
            <Label>
              {#if isConverting}
                変換中...
              {:else}
                変換する
              {/if}
            </Label>
          </Button>

          {#if selectedFile}
            <Button variant="outlined" onclick={handleReset} disabled={isConverting}>
              <Label>リセット</Label>
            </Button>
          {/if}
        </div>
      </Content>
    </Card>
  </div>
</main>

<Notification
  message={notificationMessage}
  type={notificationType}
  open={notificationOpen}
  onClose={() => { notificationOpen = false; }}
/>

<style>
  .app-container {
    max-width: 600px;
    margin: 2rem auto;
    padding: 0 1rem;
    font-family: sans-serif;
  }

  .app-title {
    text-align: center;
    font-size: 2rem;
    color: #6200ee;
    margin-bottom: 0.5rem;
  }

  .app-subtitle {
    text-align: center;
    color: #666;
    margin-bottom: 2rem;
  }

  .action-buttons {
    display: flex;
    gap: 1rem;
    justify-content: center;
    margin-top: 1.5rem;
  }

  .error-message {
    color: #b00020;
    background: #fdecea;
    border-radius: 4px;
    padding: 0.75rem 1rem;
    margin: 1rem 0;
    font-size: 0.9rem;
  }

  .success-message {
    color: #1b5e20;
    font-size: 0.9rem;
    margin-bottom: 0.5rem;
  }

  .success-actions {
    margin: 1rem 0;
  }
</style>
