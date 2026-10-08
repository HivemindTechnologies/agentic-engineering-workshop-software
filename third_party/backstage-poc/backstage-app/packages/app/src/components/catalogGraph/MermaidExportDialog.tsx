import { alertApiRef, useApi } from '@backstage/core-plugin-api';
import Button from '@material-ui/core/Button';
import Dialog from '@material-ui/core/Dialog';
import DialogActions from '@material-ui/core/DialogActions';
import DialogContent from '@material-ui/core/DialogContent';
import DialogTitle from '@material-ui/core/DialogTitle';
import TextField from '@material-ui/core/TextField';
import FileCopyIcon from '@material-ui/icons/FileCopy';
import { useCallback, useRef } from 'react';
import { useTranslationRef } from '@backstage/frontend-plugin-api';
import { catalogGraphTranslationRef } from './catalogGraphTranslation';

export type MermaidExportDialogProps = {
  open: boolean;
  onClose: () => void;
  mermaidText: string;
};

export function MermaidExportDialog({
  open,
  onClose,
  mermaidText,
}: MermaidExportDialogProps) {
  const { t } = useTranslationRef(catalogGraphTranslationRef);
  const alertApi = useApi(alertApiRef);
  const textFieldRef = useRef<HTMLTextAreaElement>(null);

  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(mermaidText);
      alertApi.post({
        message: t('catalogGraphPage.mermaidExport.copySuccess'),
        severity: 'success',
        display: 'transient',
      });
    } catch {
      textFieldRef.current?.focus();
      textFieldRef.current?.select();
      alertApi.post({
        message: t('catalogGraphPage.mermaidExport.copyFallback'),
        severity: 'info',
        display: 'transient',
      });
    }
  }, [alertApi, mermaidText, t]);

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>{t('catalogGraphPage.mermaidExport.title')}</DialogTitle>
      <DialogContent>
        <TextField
          inputRef={textFieldRef}
          value={mermaidText}
          multiline
          fullWidth
          minRows={12}
          maxRows={24}
          variant="outlined"
          InputProps={{ readOnly: true }}
          onFocus={event => event.target.select()}
        />
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>{t('catalogGraphPage.mermaidExport.close')}</Button>
        <Button
          color="primary"
          variant="contained"
          startIcon={<FileCopyIcon />}
          onClick={handleCopy}
          disabled={!mermaidText}
        >
          {t('catalogGraphPage.mermaidExport.copy')}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
