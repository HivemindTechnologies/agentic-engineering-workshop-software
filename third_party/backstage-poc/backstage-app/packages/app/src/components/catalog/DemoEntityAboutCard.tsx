import CodeIcon from '@material-ui/icons/Code';
import DocsIcon from '@material-ui/icons/Description';
import EditIcon from '@material-ui/icons/Edit';
import CachedIcon from '@material-ui/icons/Cached';
import IconButton from '@material-ui/core/IconButton';
import { makeStyles } from '@material-ui/core/styles';
import { useCallback } from 'react';
import { HeaderIconLinkRow, Link } from '@backstage/core-components';
import {
  alertApiRef,
  errorApiRef,
  useApi,
  useRouteRef,
} from '@backstage/core-plugin-api';
import {
  AboutContent,
  catalogPlugin,
  catalogTranslationRef,
} from '@backstage/plugin-catalog';
import {
  EntityInfoCard,
  catalogApiRef,
  useEntity,
} from '@backstage/plugin-catalog-react';
import { useEntityPermission } from '@backstage/plugin-catalog-react/alpha';
import { catalogEntityRefreshPermission } from '@backstage/plugin-catalog-common/alpha';
import {
  ANNOTATION_EDIT_URL,
  ANNOTATION_LOCATION,
  stringifyEntityRef,
} from '@backstage/catalog-model';
import {
  TECHDOCS_ANNOTATION,
  TECHDOCS_EXTERNAL_ANNOTATION,
} from '@backstage/plugin-techdocs-common';
import { buildTechDocsURL } from '@backstage/plugin-techdocs-react';
import { useTranslationRef } from '@backstage/core-plugin-api/alpha';

/** Workshop annotation: AboutCard VIEW SOURCE without TechDocs dir:→GitHub coupling. */
export const VIEW_SOURCE_ANNOTATION = 'demo.example.com/view-source';

const useStyles = makeStyles({
  linkContainer: {
    border: '1px solid var(--bui-border-1)',
    borderLeft: 'none',
    borderRight: 'none',
    marginBottom: 'var(--bui-space-6)',
  },
});

/**
 * About card that wires VIEW SOURCE from demo.example.com/view-source (HTTP URL)
 * so TechDocs can keep using managed-by-location for local dir: refs.
 */
export function DemoEntityAboutCard() {
  const classes = useStyles();
  const { entity } = useEntity();
  const catalogApi = useApi(catalogApiRef);
  const alertApi = useApi(alertApiRef);
  const errorApi = useApi(errorApiRef);
  const { t } = useTranslationRef(catalogTranslationRef);
  const viewTechDoc = useRouteRef(catalogPlugin.externalRoutes.viewTechDoc);
  const { allowed: canRefresh } = useEntityPermission(
    catalogEntityRefreshPermission,
  );

  const viewSourceUrl =
    entity.metadata.annotations?.[VIEW_SOURCE_ANNOTATION] ??
    entity.metadata.links?.find(l => /^source/i.test(l.title ?? ''))?.url;

  const editUrl = entity.metadata.annotations?.[ANNOTATION_EDIT_URL];
  const entityLocation = entity.metadata.annotations?.[ANNOTATION_LOCATION];
  const allowRefresh =
    entityLocation?.startsWith('url:') || entityLocation?.startsWith('file:');

  const hasTechdocs = Boolean(
    entity.metadata.annotations?.[TECHDOCS_ANNOTATION] ||
      entity.metadata.annotations?.[TECHDOCS_EXTERNAL_ANNOTATION],
  );

  const refreshEntity = useCallback(async () => {
    try {
      await catalogApi.refreshEntity(stringifyEntityRef(entity));
      alertApi.post({
        message: t('aboutCard.refreshScheduledMessage'),
        severity: 'info',
        display: 'transient',
      });
    } catch (e) {
      errorApi.post(e as Error);
    }
  }, [catalogApi, entity, alertApi, t, errorApi]);

  const techdocsHref =
    hasTechdocs && viewTechDoc
      ? buildTechDocsURL(entity, viewTechDoc)
      : undefined;

  const links = [
    {
      label: t('aboutCard.viewSource'),
      disabled: !viewSourceUrl,
      icon: <CodeIcon />,
      href: viewSourceUrl,
    },
    {
      label: t('aboutCard.viewTechdocs'),
      disabled: !techdocsHref,
      icon: <DocsIcon />,
      href: techdocsHref,
    },
  ];

  return (
    <EntityInfoCard
      title={t('aboutCard.title')}
      headerActions={
        <>
          {allowRefresh && canRefresh && (
            <IconButton
              aria-label={t('aboutCard.refreshButtonAriaLabel')}
              title={t('aboutCard.refreshButtonTitle')}
              onClick={refreshEntity}
            >
              <CachedIcon />
            </IconButton>
          )}
          <IconButton
            component={Link}
            aria-label={t('aboutCard.editButtonAriaLabel')}
            disabled={!editUrl}
            title={t('aboutCard.editButtonTitle')}
            to={editUrl ?? '#'}
          >
            <EditIcon />
          </IconButton>
        </>
      }
    >
      <div className={classes.linkContainer}>
        <HeaderIconLinkRow links={links} />
      </div>
      <AboutContent entity={entity} />
    </EntityInfoCard>
  );
}
