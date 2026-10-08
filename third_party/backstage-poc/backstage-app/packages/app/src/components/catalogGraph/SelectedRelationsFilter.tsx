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
import { useRelations } from './useRelations';

export type Props = {
  relations?: string[];
  value: string[] | undefined;
  onChange: (value: string[] | undefined) => void;
};

const useStyles = makeStyles(
  {
    formControl: {
      maxWidth: 300,
    },
  },
  { name: 'PluginCatalogGraphSelectedRelationsFilter' },
);

export const SelectedRelationsFilter = (props: Props) => {
  const { relations: incomingRelations, value, onChange } = props;
  const classes = useStyles();
  const { relations, includeRelation } = useRelations({
    relations: incomingRelations,
  });
  const defaultValue = useMemo(
    () => relations.filter(rel => includeRelation(rel)),
    [relations, includeRelation],
  );
  const { t } = useTranslationRef(catalogGraphTranslationRef);

  const handleChange = useCallback(
    (_: unknown, v: string[]) => {
      onChange(v);
    },
    [onChange],
  );

  const handleEmpty = useCallback(() => {
    onChange(value?.length ? value : undefined);
  }, [value, onChange]);

  return (
    <Box pb={1} pt={1}>
      <Typography variant="button">
        {t('catalogGraphPage.selectedRelationsFilter.title')}
      </Typography>
      <Autocomplete
        className={classes.formControl}
        multiple
        limitTags={4}
        disableCloseOnSelect
        aria-label={t('catalogGraphPage.selectedRelationsFilter.title')}
        options={relations}
        value={value ?? defaultValue}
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
            label={option}
          />
        )}
        size="small"
        popupIcon={<ExpandMoreIcon data-testid="selected-relations-expand" />}
        renderInput={params => <TextField {...params} variant="outlined" />}
      />
    </Box>
  );
};
