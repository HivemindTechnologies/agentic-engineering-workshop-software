/*
 * Copyright 2021 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
import { Select, SelectedItems } from '@backstage/core-components';
import { useTranslationRef } from '@backstage/frontend-plugin-api';
import Box from '@material-ui/core/Box';
import { useCallback } from 'react';
import { catalogGraphTranslationRef } from './catalogGraphTranslation';

type Curve = 'curveStepBefore' | 'curveMonotoneX';

export type Props = {
  value: Curve;
  onChange: (value: 'curveStepBefore' | 'curveMonotoneX') => void;
};

const curves: Array<Curve> = ['curveMonotoneX', 'curveStepBefore'];

export const CurveFilter = ({ value, onChange }: Props) => {
  const { t } = useTranslationRef(catalogGraphTranslationRef);
  const CURVE_DISPLAY_NAMES: Record<Curve, string> = {
    curveMonotoneX: t('catalogGraphPage.curveFilter.curveMonotoneX'),
    curveStepBefore: t('catalogGraphPage.curveFilter.curveStepBefore'),
  };

  const handleChange = useCallback(
    (v: SelectedItems) => onChange(v as Curve),
    [onChange],
  );

  return (
    <Box pb={1} pt={1}>
      <Select
        label={t('catalogGraphPage.curveFilter.title')}
        selected={value}
        items={curves.map(v => ({
          label: CURVE_DISPLAY_NAMES[v],
          value: v,
        }))}
        onChange={handleChange}
      />
    </Box>
  );
};
