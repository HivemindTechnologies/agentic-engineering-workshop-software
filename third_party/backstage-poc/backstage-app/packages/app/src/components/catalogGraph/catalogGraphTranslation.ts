/*
 * Copyright 2025 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
import { createTranslationRef } from '@backstage/frontend-plugin-api';

/** Translation ref for the custom Catalog Graph page (includes Name filter). */
export const catalogGraphTranslationRef = createTranslationRef({
  id: 'catalog-graph',
  messages: {
    catalogGraphCard: {
      title: 'Relations',
      deepLinkTitle: 'View graph',
    },
    catalogGraphPage: {
      title: 'Catalog Graph',
      filterToggleButtonTitle: 'Filters',
      supportButtonDescription:
        'Start tracking your component in by adding it to the software catalog.',
      simplifiedSwitchLabel: 'Simplified',
      mergeRelationsSwitchLabel: 'Merge relations',
      zoomOutDescription:
        'Use pinch & zoom to move around the diagram. Click to change active node, shift click to navigate to entity.',
      curveFilter: {
        title: 'Curve',
        curveMonotoneX: 'Monotone X',
        curveStepBefore: 'Step Before',
      },
      directionFilter: {
        title: 'Direction',
        leftToRight: 'Left to right',
        rightToLeft: 'Right to left',
        topToBottom: 'Top to bottom',
        bottomToTop: 'Bottom to top',
      },
      maxDepthFilter: {
        title: 'Max depth',
        inputPlaceholder: '∞ Infinite',
        clearButtonAriaLabel: 'clear max depth',
      },
      selectedKindsFilter: {
        title: 'Kinds',
      },
      selectedRelationsFilter: {
        title: 'Relations',
      },
      layerFilter: {
        title: 'Layer',
      },
      datasourceFilter: {
        title: 'Datasource',
      },
      nameFilter: {
        title: 'Name',
      },
      resetFiltersButtonTitle: 'Reset Filters',
      resetZoomButtonTitle: 'Reset Zoom',
      apisResourcesComponentsFilterTitle:
        'Only APIs, Resources & Components',
      mermaidExport: {
        title: 'Export Mermaid diagram',
        buttonTitle: 'Export Mermaid',
        copy: 'Copy to clipboard',
        close: 'Close',
        copySuccess: 'Mermaid diagram copied to clipboard',
        copyFallback: 'Select the text and copy manually',
      },
    },
  },
});
