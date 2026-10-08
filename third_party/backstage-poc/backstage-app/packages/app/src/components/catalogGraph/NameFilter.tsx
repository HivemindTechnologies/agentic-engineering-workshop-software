/*
 * Copyright 2021 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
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

export type NameFilterOption = {
  id: string;
  label: string;
};

export type Props = {
  options: NameFilterOption[];
  value: string[] | undefined;
  onChange: (value: string[] | undefined) => void;
};

const useStyles = makeStyles(
  {
    formControl: {
      maxWidth: 300,
    },
  },
  { name: 'PluginCatalogGraphNameFilter' },
);

export const NameFilter = ({ options, value, onChange }: Props) => {
  const classes = useStyles();
  const { t } = useTranslationRef(catalogGraphTranslationRef);

  const selectedOptions = useMemo(
    () => options.filter(o => (value ?? []).includes(o.id)),
    [options, value],
  );

  const handleChange = useCallback(
    (_: unknown, v: NameFilterOption[]) => {
      onChange(v.length > 0 ? v.map(o => o.id) : undefined);
    },
    [onChange],
  );

  const handleEmpty = useCallback(() => {
    onChange(value?.length ? value : undefined);
  }, [value, onChange]);

  return (
    <Box pb={1} pt={1}>
      <Typography variant="button">
        {t('catalogGraphPage.nameFilter.title')}
      </Typography>
      <Autocomplete
        className={classes.formControl}
        multiple
        limitTags={4}
        disableCloseOnSelect
        aria-label={t('catalogGraphPage.nameFilter.title')}
        options={options}
        value={selectedOptions}
        getOptionLabel={option => option.label}
        getOptionSelected={(option, val) => option.id === val.id}
        onChange={handleChange}
        onBlur={handleEmpty}
        renderOption={(option, { selected }) => (
          <FormControlLabel
            control={
              <Checkbox
                icon={<CheckBoxOutlineBlankIcon fontSize="small" />}
                checkedIcon={<CheckBoxIcon fontSize="small" />}
                checked={selected}
              />
            }
            label={option.label}
          />
        )}
        size="small"
        popupIcon={<ExpandMoreIcon data-testid="selected-names-expand" />}
        renderInput={params => <TextField {...params} variant="outlined" />}
      />
    </Box>
  );
};
