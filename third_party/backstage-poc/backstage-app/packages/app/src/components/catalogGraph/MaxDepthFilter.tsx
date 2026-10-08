/*
 * Copyright 2021 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
import { useTranslationRef } from '@backstage/frontend-plugin-api';
import Box from '@material-ui/core/Box';
import FormControl from '@material-ui/core/FormControl';
import IconButton from '@material-ui/core/IconButton';
import InputAdornment from '@material-ui/core/InputAdornment';
import OutlinedInput from '@material-ui/core/OutlinedInput';
import Typography from '@material-ui/core/Typography';
import { makeStyles } from '@material-ui/core/styles';
import ClearIcon from '@material-ui/icons/Clear';
import { ChangeEvent, useCallback, useEffect, useRef, useState } from 'react';
import { catalogGraphTranslationRef } from './catalogGraphTranslation';

export type Props = {
  value: number;
  onChange: (value: number) => void;
};

const useStyles = makeStyles(
  {
    formControl: {
      width: '100%',
      maxWidth: 300,
    },
  },
  { name: 'PluginCatalogGraphMaxDepthFilter' },
);

export const MaxDepthFilter = ({ value, onChange }: Props) => {
  const classes = useStyles();
  const onChangeRef = useRef(onChange);
  const [currentValue, setCurrentValue] = useState(value);
  const { t } = useTranslationRef(catalogGraphTranslationRef);

  useEffect(() => {
    onChangeRef.current = onChange;
  }, [onChange]);

  useEffect(() => {
    setCurrentValue(value);
  }, [value]);

  const handleChange = useCallback((event: ChangeEvent<HTMLInputElement>) => {
    const newValueNumeric = Number(event.target.value);
    const newValue =
      Number.isFinite(newValueNumeric) && newValueNumeric > 0
        ? newValueNumeric
        : Number.POSITIVE_INFINITY;
    setCurrentValue(newValue);
    onChangeRef.current(newValue);
  }, []);

  const reset = useCallback(() => {
    setCurrentValue(Number.POSITIVE_INFINITY);
    onChangeRef.current(Number.POSITIVE_INFINITY);
  }, []);

  return (
    <Box pb={1} pt={1}>
      <FormControl variant="outlined" className={classes.formControl}>
        <Typography variant="button">
          {t('catalogGraphPage.maxDepthFilter.title')}
        </Typography>
        <OutlinedInput
          type="number"
          placeholder={t('catalogGraphPage.maxDepthFilter.inputPlaceholder')}
          value={Number.isFinite(currentValue) ? String(currentValue) : ''}
          onChange={handleChange}
          endAdornment={
            <InputAdornment position="end">
              <IconButton
                aria-label={t(
                  'catalogGraphPage.maxDepthFilter.clearButtonAriaLabel',
                )}
                onClick={reset}
                edge="end"
              >
                <ClearIcon />
              </IconButton>
            </InputAdornment>
          }
          inputProps={{ 'aria-label': 'maxp' }}
          labelWidth={0}
        />
      </FormControl>
    </Box>
  );
};
