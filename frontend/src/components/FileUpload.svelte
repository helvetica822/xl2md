<script lang="ts">
  /**
   * FileUpload コンポーネント (T054)
   * @smui/button + HTML5ドラッグ&ドロップ、.xlsxのみ受付
   */
  import Button, { Label } from '@smui/button';

  interface Props {
    onFileSelect: (file: File) => void;
    disabled?: boolean;
    selectedFileName?: string;
  }

  let { onFileSelect, disabled = false, selectedFileName = '' }: Props = $props();

  let isDragging = $state(false);
  let fileInput: HTMLInputElement;

  function handleFileSelect(files: FileList | null): void {
    if (!files || files.length === 0) return;
    const file = files[0];
    if (!file.name.endsWith('.xlsx')) {
      alert('.xlsxファイルのみアップロードできます');
      return;
    }
    onFileSelect(file);
  }

  function handleInputChange(event: Event): void {
    const target = event.target as HTMLInputElement;
    handleFileSelect(target.files);
  }

  function handleDragOver(event: DragEvent): void {
    event.preventDefault();
    isDragging = true;
  }

  function handleDragLeave(): void {
    isDragging = false;
  }

  function handleDrop(event: DragEvent): void {
    event.preventDefault();
    isDragging = false;
    handleFileSelect(event.dataTransfer?.files ?? null);
  }

  function handleButtonClick(): void {
    fileInput.click();
  }
</script>

<div
  class="file-upload-area"
  class:dragging={isDragging}
  ondragover={handleDragOver}
  ondragleave={handleDragLeave}
  ondrop={handleDrop}
  role="region"
  aria-label="ファイルアップロードエリア"
>
  <input
    bind:this={fileInput}
    type="file"
    accept=".xlsx"
    style="display: none"
    onchange={handleInputChange}
    {disabled}
  />

  <div class="upload-content">
    <p class="upload-hint">
      {selectedFileName ? `選択ファイル: ${selectedFileName}` : 'Excelファイル (.xlsx) をドラッグするか、ボタンをクリックしてください'}
    </p>
    <Button
      variant="raised"
      onclick={handleButtonClick}
      {disabled}
    >
      <Label>ファイルを選択</Label>
    </Button>
  </div>
</div>

<style>
  .file-upload-area {
    border: 2px dashed #ccc;
    border-radius: 8px;
    padding: 2rem;
    text-align: center;
    transition: border-color 0.2s, background-color 0.2s;
    cursor: pointer;
  }

  .file-upload-area.dragging {
    border-color: #6200ee;
    background-color: #f3e5f5;
  }

  .upload-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
  }

  .upload-hint {
    color: #666;
    margin: 0;
    font-size: 0.9rem;
  }
</style>
