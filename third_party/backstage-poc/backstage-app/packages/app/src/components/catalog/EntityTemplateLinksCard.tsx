import Box from '@material-ui/core/Box';
import Typography from '@material-ui/core/Typography';
import ImageList from '@material-ui/core/ImageList';
import ImageListItem from '@material-ui/core/ImageListItem';
import useMediaQuery from '@material-ui/core/useMediaQuery';
import { makeStyles } from '@material-ui/core/styles';
import type { Theme } from '@material-ui/core/styles';
import LanguageIcon from '@material-ui/icons/Language';
import type { ReactNode } from 'react';
import { InfoCard, type InfoCardVariants, Link } from '@backstage/core-components';
import type { EntityLink } from '@backstage/catalog-model';
import { useApp } from '@backstage/core-plugin-api';
import type { IconComponent } from '@backstage/core-plugin-api';
import { useEntity } from '@backstage/plugin-catalog-react';
import { useArchitectureCoordinates } from './ArchitectureCoordinatesContext';

// -----------------------------------------------------------------------------
// Copies / alterations (from Backstage). Grep for @Reference to jump to origin.
// -----------------------------------------------------------------------------

const DEFAULT_TITLE = 'Links';
const DEFAULT_EMPTY_MESSAGE = 'No links defined for this entity.';

export type EntityLinksCardShellProps = {
  links?: EntityLink[] | undefined;
  title?: string;
  variant?: InfoCardVariants;
  emptyMessage?: ReactNode;
  children: ReactNode;
};

/**
 * @Reference: backstage-code/plugins/catalog/src/components/EntityLinksCard/EntityLinksCard.tsx#L43-58
 * Card shell for entity links. Accepts a single child (the links group) so the core
 * component can be reused: pass LinksGroup for default behaviour or TemplateLinksGroup
 * for template-aware links.
 */
export function EntityLinksCardShell({
  links,
  title = DEFAULT_TITLE,
  variant,
  emptyMessage = (
    <Typography color="textSecondary">{DEFAULT_EMPTY_MESSAGE}</Typography>
  ),
  children,
}: EntityLinksCardShellProps) {
  const hasLinks = links && links.length > 0;
  return (
    <InfoCard title={title} variant={variant}>
      {hasLinks ? children : emptyMessage}
    </InfoCard>
  );
}

/**
 * @Reference: backstage-code/plugins/catalog/src/components/EntityLinksCard/useDynamicColumns.tsx#L22-51
 * Responsive column count for ImageList; would be unnecessary if Backstage exported this hook.
 */
export type Breakpoint = 'xs' | 'sm' | 'md' | 'lg' | 'xl';
export type ColumnBreakpoints = Record<Breakpoint, number>;

export const COL_DEFAULTS: ColumnBreakpoints = {
  xs: 1,
  sm: 1,
  md: 1,
  lg: 2,
  xl: 3,
};

export function useDynamicColumns(
  cols: ColumnBreakpoints | number | undefined,
): number {
  const xl = useMediaQuery((theme: Theme) => theme.breakpoints.up('xl'));
  const lg = useMediaQuery((theme: Theme) => theme.breakpoints.up('lg'));
  const md = useMediaQuery((theme: Theme) => theme.breakpoints.up('md'));
  const sm = useMediaQuery((theme: Theme) => theme.breakpoints.up('sm'));
  const breakpoint: Breakpoint = xl ? 'xl' : lg ? 'lg' : md ? 'md' : sm ? 'sm' : 'xs';
  if (typeof cols === 'number') return cols;
  return cols?.[breakpoint] ?? COL_DEFAULTS[breakpoint];
}

/**
 * @Reference: backstage-code/plugins/catalog/src/components/EntityLinksCard/IconLink.tsx#L25-56
 * Icon + link row used by catalog EntityLinksCard. Icon uses fontSize inherit (Typography body1 = 16px);
 * ListItemIcon in org plugin would be 24px, so we use this for visual parity with the catalog card.
 */
export type IconLinkProps = {
  href: string;
  text?: string;
  Icon?: IconComponent;
  disabled?: boolean;
};

const useIconLinkStyles = makeStyles(theme => ({
  svgIcon: {
    display: 'inline-block',
    '& svg': {
      display: 'inline-block',
      fontSize: 'inherit',
      verticalAlign: 'baseline',
    },
  },
  linkDisabled: {
    pointerEvents: 'none',
    '& a': {
      color: theme.palette.text.disabled,
    },
  },
}));

export function IconLink({ href, text, Icon, disabled }: IconLinkProps) {
  const classes = useIconLinkStyles();
  const displayText = text ?? href;
  return (
    <Box display="flex">
      <Box mr={1} className={classes.svgIcon}>
        <Typography component="div">
          {Icon ? <Icon /> : <LanguageIcon />}
        </Typography>
      </Box>
      <Box flexGrow={1} className={disabled ? classes.linkDisabled : undefined}>
        <Link to={disabled ? '#' : href} target="_blank" rel="noopener">
          {displayText}
        </Link>
      </Box>
    </Box>
  );
}

// -----------------------------------------------------------------------------
// Our additions (template-aware links from context).
// -----------------------------------------------------------------------------

export type EntityLinkWithTemplate = {
  url: string;
  title?: string;
  icon?: string;
};

export type TemplateLinksGroupProps = {
  links: EntityLinkWithTemplate[];
  cols?: ColumnBreakpoints | number;
};

/** Link group that resolves template URLs from context at render. Template links are disabled until a tenant is selected. */
function TemplateLinksGroup({ links, cols }: TemplateLinksGroupProps) {
  const app = useApp();
  const numOfCols = useDynamicColumns(cols);
  const { isTemplateLink, resolveTemplateUrl, resolveTemplateText, isTenantSelected } =
    useArchitectureCoordinates();
  const iconResolver = (key: string | undefined): IconComponent =>
    key ? (app.getSystemIcon(key) ?? LanguageIcon) : LanguageIcon;

  return (
    <ImageList rowHeight="auto" cols={numOfCols}>
      {links.map(({ url, title, icon }, i) => {
        const baseText = title ?? url;
        const isTemplate = isTemplateLink(url);
        const text = baseText + (isTemplate ? resolveTemplateText(url) : '');
        const href = isTemplate ? resolveTemplateUrl(url) : url;
        const disabled = isTemplate && !isTenantSelected;
        return (
          <ImageListItem key={i}>
            <IconLink href={href} text={text} Icon={iconResolver(icon)} disabled={disabled} />
          </ImageListItem>
        );
      })}
    </ImageList>
  );
}

export type EntityTemplateLinksCardProps = {
  cols?: ColumnBreakpoints | number;
  variant?: InfoCardVariants;
};

/**
 * Entity links card with template URL resolution from context.
 * Composes EntityLinksCardShell + TemplateLinksGroup. Must be used within ArchitectureCoordinatesProvider.
 */
export function EntityTemplateLinksCard(props: EntityTemplateLinksCardProps) {
  const { cols, variant } = props;
  const { entity } = useEntity();
  const links = entity?.metadata?.links as EntityLinkWithTemplate[] | undefined;

  return (
    <EntityLinksCardShell links={links} variant={variant}>
      <TemplateLinksGroup links={links ?? []} cols={cols} />
    </EntityLinksCardShell>
  );
}
