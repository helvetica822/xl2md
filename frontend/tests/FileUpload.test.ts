/**
 * FileUpload コンポーネントテスト (T075)
 * Vitest + @testing-library/svelte を使用
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/svelte';
import FileUpload from '../src/components/FileUpload.svelte';

describe('FileUpload コンポーネント', () => {
  it('コンポーネントが正常にレンダリングされる', () => {
    render(FileUpload, {
      props: {
        onFileSelect: vi.fn(),
      },
    });
    // ファイルを選択ボタンが表示されること
    expect(screen.getByText('ファイルを選択')).toBeTruthy();
  });

  it('初期状態でデフォルトのヒントテキストが表示される', () => {
    render(FileUpload, {
      props: {
        onFileSelect: vi.fn(),
      },
    });
    expect(
      screen.getByText(/Excelファイル.*をドラッグするか/)
    ).toBeTruthy();
  });

  it('selectedFileNameが指定された場合にファイル名が表示される', () => {
    render(FileUpload, {
      props: {
        onFileSelect: vi.fn(),
        selectedFileName: 'test.xlsx',
      },
    });
    expect(screen.getByText('選択ファイル: test.xlsx')).toBeTruthy();
  });

  it('disabled=trueのときボタンが無効化される', () => {
    render(FileUpload, {
      props: {
        onFileSelect: vi.fn(),
        disabled: true,
      },
    });
    const button = screen.getByRole('button');
    expect(button).toBeTruthy();
    // disabled属性またはaria-disabledが設定されていること
    const isDisabled =
      button.hasAttribute('disabled') ||
      button.getAttribute('aria-disabled') === 'true' ||
      button.closest('[disabled]') !== null;
    expect(isDisabled).toBeTruthy();
  });

  it('ファイルアップロードエリアのrole属性がregionである', () => {
    render(FileUpload, {
      props: {
        onFileSelect: vi.fn(),
      },
    });
    expect(screen.getByRole('region')).toBeTruthy();
  });

  it('ドラッグオーバー時にスタイルが変わる', async () => {
    render(FileUpload, {
      props: {
        onFileSelect: vi.fn(),
      },
    });
    const uploadArea = screen.getByRole('region');

    // dragover イベントを発火
    await fireEvent.dragOver(uploadArea);
    expect(uploadArea.classList.contains('dragging')).toBeTruthy();

    // dragleave イベントで元に戻る
    await fireEvent.dragLeave(uploadArea);
    expect(uploadArea.classList.contains('dragging')).toBeFalsy();
  });

  it('.xlsxでないファイルはonFileSelectを呼び出さない', async () => {
    const alertMock = vi.spyOn(window, 'alert').mockImplementation(() => {});
    const onFileSelect = vi.fn();

    render(FileUpload, {
      props: { onFileSelect },
    });

    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    expect(input).toBeTruthy();

    // .csvファイルをシミュレート
    const csvFile = new File(['a,b,c'], 'test.csv', { type: 'text/csv' });
    Object.defineProperty(input, 'files', {
      value: [csvFile],
      writable: false,
    });
    await fireEvent.change(input);

    // アラートが呼ばれ、onFileSelectは呼ばれないこと
    expect(alertMock).toHaveBeenCalled();
    expect(onFileSelect).not.toHaveBeenCalled();

    alertMock.mockRestore();
  });

  it('.xlsxファイルを選択するとonFileSelectが呼び出される', async () => {
    const onFileSelect = vi.fn();

    render(FileUpload, {
      props: { onFileSelect },
    });

    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    expect(input).toBeTruthy();

    // .xlsxファイルをシミュレート
    const xlsxFile = new File(['dummy'], 'test.xlsx', {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    });
    Object.defineProperty(input, 'files', {
      value: [xlsxFile],
      writable: false,
    });
    await fireEvent.change(input);

    // onFileSelectが呼ばれること
    expect(onFileSelect).toHaveBeenCalledWith(xlsxFile);
  });
});
