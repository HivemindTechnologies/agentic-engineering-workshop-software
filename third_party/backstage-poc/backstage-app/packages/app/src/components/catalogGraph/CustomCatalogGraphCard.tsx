/*
 * Custom Relations card that links "View graph" to the catalog graph page with Name filter.
 */
import {
  getCompoundEntityRef,
  parseEntityRef,
  stringifyEntityRef,
} from '@backstage/catalog-model';
import { InfoCard } from '@backstage/core-components';
import { useAnalytics } from '@backstage/core-plugin-api';
import {
  humanizeEntityRef,
  useEntity,
  entityRouteRef,
} from '@backstage/plugin-catalog-react';
import { useRouteRef } from '@backstage/core-plugin-api';
import {
  Direction,
  EntityRelationsGraph,
  type EntityRelationsGraphProps,
} from '@backstage/plugin-catalog-graph';
import type { EntityNode } from '@backstage/plugin-catalog-graph';
import { makeStyles } from '@material-ui/core/styles';
import qs from 'qs';
import React, { useCallback, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslationRef } from '@backstage/frontend-plugin-api';
import classNames from 'classnames';
import { CustomGraphNode } from './CustomGraphNode';
import { catalogGraphTranslationRef } from './catalogGraphTranslation';

const CUSTOM_GRAPH_PAGE_PATH = '/catalog-graph';

const useStyles = makeStyles(
  {
    card: ({ height }: { height?: number }) => ({
      display: 'flex',
      flexDirection: 'column',
      ...(height && {
        height,
        maxHeight: height,
        minHeight: height,
      }),
    }),
    graph: ({ height }: { height?: number }) => ({
      flex: height ? '0 0 auto' : 1,
      minHeight: 0,
      ...(height && { height }),
    }),
  },
  { name: 'CustomCatalogGraphCard' },
);

export type CustomCatalogGraphCardProps = Partial<EntityRelationsGraphProps> & {
  variant?: 'gridItem' | 'fullHeight';
  height?: number;
  title?: string;
  action?: React.ReactNode;
};

export function CustomCatalogGraphCard(props: CustomCatalogGraphCardProps) {
  const { t } = useTranslationRef(catalogGraphTranslationRef);
  const {
    variant = 'gridItem',
    relationPairs,
    maxDepth = 1,
    unidirectional = true,
    mergeRelations = true,
    direction = Direction.LEFT_RIGHT,
    kinds,
    relations,
    entityFilter,
    height,
    className,
    action,
    rootEntityNames,
    onNodeClick,
    title = t('catalogGraphCard.title'),
    zoom = 'enable-on-click',
  } = props;

  const { entity } = useEntity();
  const entityName = useMemo(() => getCompoundEntityRef(entity), [entity]);
  const catalogEntityRoute = useRouteRef(entityRouteRef);
  const navigate = useNavigate();
  const classes = useStyles({ height });
  const analytics = useAnalytics();

  const defaultOnNodeClick = useCallback(
    (node: EntityNode, _: React.MouseEvent<unknown>) => {
      const nodeEntityName = parseEntityRef(node.id);
      const path = catalogEntityRoute({
        kind: nodeEntityName.kind.toLocaleLowerCase('en-US'),
        namespace: nodeEntityName.namespace.toLocaleLowerCase('en-US'),
        name: nodeEntityName.name,
      });
      analytics.captureEvent(
        'click',
        node.entity.metadata.title ?? humanizeEntityRef(nodeEntityName),
        { attributes: { to: path } },
      );
      navigate(path);
    },
    [catalogEntityRoute, navigate, analytics],
  );

  const catalogGraphParams = qs.stringify(
    {
      rootEntityRefs: [stringifyEntityRef(entity)],
      maxDepth,
      unidirectional,
      mergeRelations,
      selectedKinds: kinds,
      selectedRelations: relations,
      direction,
    },
    { arrayFormat: 'brackets', addQueryPrefix: true },
  );
  const catalogGraphUrl = `${CUSTOM_GRAPH_PAGE_PATH}${catalogGraphParams}`;

  return (
    <InfoCard
      title={title}
      action={action}
      cardClassName={classes.card}
      variant={variant}
      noPadding
      deepLink={{
        title: t('catalogGraphCard.deepLinkTitle'),
        link: catalogGraphUrl,
      }}
    >
      <EntityRelationsGraph
        {...props}
        rootEntityNames={rootEntityNames ?? entityName}
        onNodeClick={onNodeClick ?? defaultOnNodeClick}
        className={classNames(classes.graph, className)}
        maxDepth={maxDepth}
        unidirectional={unidirectional}
        mergeRelations={mergeRelations}
        direction={direction}
        relationPairs={relationPairs}
        kinds={kinds}
        entityFilter={entityFilter}
        renderNode={({ node }) => <CustomGraphNode node={node} />}
        zoom={zoom}
      />
    </InfoCard>
  );
}
