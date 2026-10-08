import { useTranslationRef } from '@backstage/frontend-plugin-api';
import Box from '@material-ui/core/Box';
import Checkbox from '@material-ui/core/Checkbox';
import FormControlLabel from '@material-ui/core/FormControlLabel';
import TextField from '@material-ui/core/TextField';
import Typography from '@material-ui/core/Typography';
import { makeStyles } from '@material-ui/core/styles';
import CheckBoxIcon from '@material-ui/icons/CheckBox';
import CheckBoxOutlineBlankIcon from '@material-ui/icons/CheckBoxOutlineBlank';
import ExpandMoreIcon from '@material-ui/icons/ExpandMore';
import Autocomplete from '@material-ui/lab/Autocomplete';
import { useCallback, useMemo } from 'react';
import { catalogGraphTranslationRef } from './catalogGraphTranslation';

export type Props = {
  options: string[];
  value: string[] | undefined;
  onChange: (value: string[] | undefined) => void;
};

const useStyles = makeStyles(
  {
    formControl: {
      maxWidth: 300,
    },
  },
  { name: 'CatalogGraphDatasourceFilter' },
);

export function DatasourceFilter({ options, value, onChange }: Props) {
  const classes = useStyles();
  const { t } = useTranslationRef(catalogGraphTranslationRef);

  const normalizedOptions = useMemo(
    () => options.map(o => o.toLowerCase()),
    [options],
  );

  const handleChange = useCallback(
    (_: unknown, v: string[]) => {
      const normalizedSelected = v.map(x => x.toLowerCase());
      onChange(
        normalizedOptions.length > 0 &&
          normalizedOptions.every(o => normalizedSelected.includes(o))
          ? undefined
          : normalizedSelected,
      );
    },
    [onChange, normalizedOptions],
  );

  const selected = useMemo(
    () =>
      (value ?? normalizedOptions).map(v => {
        const idx = normalizedOptions.indexOf(v);
        return idx >= 0 ? options[idx] : v;
      }),
    [value, normalizedOptions, options],
  );

  if (!options.length) return <></>;

  return (
    <Box pb={1} pt={1}>
      <Typography variant="button">
        {t('catalogGraphPage.datasourceFilter.title')}
      </Typography>
      <Autocomplete
        className={classes.formControl}
        multiple
        limitTags={4}
        disableCloseOnSelect
        aria-label={t('catalogGraphPage.datasourceFilter.title')}
        options={options}
        value={selected}
        getOptionLabel={o => o}
        onChange={handleChange}
        renderOption={(option, { selected: isSelected }) => (
          <FormControlLabel
            control={
              <Checkbox
                icon={<CheckBoxOutlineBlankIcon fontSize="small" />}
                checkedIcon={<CheckBoxIcon fontSize="small" />}
                checked={isSelected}
              />
            }
            label={option}
          />
        )}
        size="small"
        popupIcon={<ExpandMoreIcon data-testid="datasource-expand" />}
        renderInput={params => <TextField {...params} variant="outlined" />}
      />
    </Box>
  );
}

