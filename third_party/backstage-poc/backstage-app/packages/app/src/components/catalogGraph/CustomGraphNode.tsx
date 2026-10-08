/*
 * Custom graph node: kind icon + title (like DefaultRenderNode), plus System/Group and Type lines.
 */
import { DEFAULT_NAMESPACE } from '@backstage/catalog-model';
import type { IconComponent } from '@backstage/core-plugin-api';
import type { EntityNode } from '@backstage/plugin-catalog-graph';
import { useEntityPresentation } from '@backstage/plugin-catalog-react';
import SvgIcon, { type SvgIconProps } from '@material-ui/core/SvgIcon';
import { makeStyles } from '@material-ui/core/styles';
import classNames from 'classnames';
import { useLayoutEffect, useRef, useState } from 'react';

const LINE_HEIGHT = 14;
const TITLE_FONT_SIZE = 15;
const PADDING = 10;

/** Close button constants. */
const CLOSE_BTN_R = 10;
const CLOSE_BTN_OFFSET = CLOSE_BTN_R + 3;

/** Rounded-rect nodes (e.g. Component): corner radius in SVG units. */
const ROUNDED_CORNER_RADIUS = 18;

/** Bookmark / tag cut (System, Domain, Group): one corner on the top-right. */
const BOOKMARK_TRIM_MAX = 20;
const BOOKMARK_WIDTH_FRAC = 4.25;
const BOOKMARK_HEIGHT_FRAC = 4.25;

/** Visual outline of the node card; maps from catalog entity kind. */
type NodeOutlineStyle = 'rounded' | 'square' | 'bookmark';

function nodeOutlineForKind(kind: string | undefined): NodeOutlineStyle {
  switch ((kind ?? '').toLowerCase()) {
    case 'component':
      return 'rounded';
    case 'resource':
    case 'api':
      return 'square';
    case 'system':
    case 'domain':
    case 'group':
      return 'bookmark';
    default:
      return 'rounded';
  }
}

/** Rectangle with a single 45° cut on the top-right (tag / bookmark accent). */
function bookmarkCornerPath(w: number, h: number, c: number): string {
  const cc = Math.min(c, w / 2.75, h / 1.85);
  return `M 0,0 L ${w - cc},0 L ${w},${cc} L ${w},${h} L 0,${h} Z`;
}

/** Same pattern as @backstage/plugin-catalog-graph DefaultRenderNode / EntityIcon. */
function EntityIcon({
  icon,
  width,
  height,
  ...props
}: SvgIconProps & { icon?: IconComponent; width: number; height: number }) {
  const Icon = (icon ?? SvgIcon) as typeof SvgIcon;
  return (
    <Icon
      style={{ width, height, fontSize: height }}
      width={width}
      height={height}
      {...props}
    />
  );
}

const useStyles = makeStyles(
  theme => ({
    node: {
      fill: theme.palette.grey[300],
      stroke: theme.palette.grey[300],
      '&.primary': {
        fill: theme.palette.primary.light,
        stroke: theme.palette.primary.light,
      },
      '&.secondary': {
        fill: theme.palette.secondary.light,
        stroke: theme.palette.secondary.light,
      },
    },
    text: {
      fill: theme.palette.getContrastText(theme.palette.grey[300]),
      fontSize: 12,
      '&.primary': {
        fill: theme.palette.primary.contrastText,
      },
      '&.secondary': {
        fill: theme.palette.secondary.contrastText,
      },
      '&.focused': {
        fontWeight: 'bold',
      },
    },
    titleLine: {
      fontSize: TITLE_FONT_SIZE,
      fontWeight: 700,
    },
    closeBtn: {
      fill: theme.palette.grey[300],
      stroke: 'none',
      '&.primary': {
        fill: theme.palette.primary.light,
      },
      '&.secondary': {
        fill: theme.palette.secondary.light,
      },
    },
    clickable: {
      cursor: 'pointer',
    },
    nodeWrapper: {
      '&:hover $closeBtnGroup': {
        opacity: 1,
        pointerEvents: 'auto',
      },
    },
    closeBtnGroup: {
      opacity: 0,
      pointerEvents: 'none',
      transition: theme.transitions.create('opacity', {
        duration: theme.transitions.duration.shorter,
      }),
    },
  }),
  { name: 'CustomGraphNode' },
);

export type CustomGraphNodeProps = {
  node: EntityNode;
  /** If true, the close button is hidden (root nodes cannot be dismissed). */
  isRoot?: boolean;
  /** Called when the user clicks the close (×) button on a non-root node. */
  onClose?: (nodeId: string) => void;
};

export function CustomGraphNode({ node, isRoot = false, onClose }: CustomGraphNodeProps) {
  const classes = useStyles();
  const textRef = useRef<SVGTextElement>(null);
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 });

  const { id, entity, color = 'default', focused, onClick } = node;
  const outlineStyle = nodeOutlineForKind(entity.kind);
  const { Icon, primaryTitle, entityRef } = useEntityPresentation(entity, {
    defaultNamespace: DEFAULT_NAMESPACE,
  });

  const displayTitle = primaryTitle ?? id;
  const spec = entity.spec as
    | { owner?: string; system?: string; type?: string }
    | undefined;
  const group = spec?.owner;
  const system = spec?.system;
  const type = spec?.type;

  const annotations = entity.metadata?.annotations ?? {};
  const medallionLayerRaw = annotations['demo.example.com/medallion-layer'];
  const medallionLayer = medallionLayerRaw?.toLowerCase();
  const layerPrefix =
    medallionLayer === 'bronze'
      ? '🥉 '
      : medallionLayer === 'silver'
        ? '🥈 '
        : medallionLayer === 'gold'
          ? '🥇 '
          : '';
  const datasource = annotations['demo.example.com/datasource'];

  const systemGroupParts = [
    system && `System: ${system}`,
    group && `Group: ${group}`,
  ].filter(Boolean) as string[];
  const systemGroupLine =
    systemGroupParts.length > 0 ? systemGroupParts.join(' - ') : null;
  const typeLine = type ? `Type: ${type}` : null;
  const datasourceLine = datasource ? `Datasource: ${datasource}` : null;

  const metaLines = [systemGroupLine, typeLine, datasourceLine].filter(Boolean) as string[];
  const hasMetaLines = metaLines.length > 0;

  /** Extra vertical gap inserted between the title and the first meta line. */
  const SPACER_EXTRA = Math.round(LINE_HEIGHT * 0.6);

  const allLines = [`${layerPrefix}${displayTitle}`, ...metaLines];
  const linesKey = allLines.join('\n');

  const hasKindIcon = Icon !== undefined && Icon !== false;
  const innerTextHeight = Math.max(dimensions.height - PADDING * 2, 0);
  const iconSize =
    innerTextHeight > 0
      ? Math.round(innerTextHeight / allLines.length)
      : LINE_HEIGHT;
  const paddedIconWidth = hasKindIcon ? iconSize + PADDING : 0;

  useLayoutEffect(() => {
    if (textRef.current) {
      const bbox = textRef.current.getBBox();
      const width = Math.ceil(bbox.width) + PADDING * 2;
      const height = Math.ceil(bbox.height) + PADDING * 2;
      if (width !== dimensions.width || height !== dimensions.height) {
        setDimensions({ width, height });
      }
    }
  }, [linesKey, dimensions.width, dimensions.height]);

  const textBlockWidth = Math.max(dimensions.width - PADDING * 2, 0);
  const totalWidth = Math.max(
    paddedIconWidth + dimensions.width,
    hasKindIcon ? paddedIconWidth + 120 : 120,
  );
  const totalHeight = Math.max(
    dimensions.height,
    hasKindIcon ? iconSize + PADDING * 2 : 48,
    48,
  );

  const textCenterX = paddedIconWidth + (textBlockWidth + PADDING * 2) / 2;

  const nodeClass = classNames(
    classes.node,
    color === 'primary' && 'primary',
    color === 'secondary' && 'secondary',
  );
  const bookmarkTrim = Math.min(
    BOOKMARK_TRIM_MAX,
    totalWidth / BOOKMARK_WIDTH_FRAC,
    totalHeight / BOOKMARK_HEIGHT_FRAC,
  );

  const background =
    outlineStyle === 'rounded' ? (
      <rect
        className={nodeClass}
        width={totalWidth}
        height={totalHeight}
        rx={ROUNDED_CORNER_RADIUS}
        ry={ROUNDED_CORNER_RADIUS}
      />
    ) : outlineStyle === 'square' ? (
      <rect className={nodeClass} width={totalWidth} height={totalHeight} />
    ) : (
      <path
        className={nodeClass}
        d={bookmarkCornerPath(totalWidth, totalHeight, bookmarkTrim)}
      />
    );

  return (
    <g
      onClick={onClick}
      className={classNames(classes.nodeWrapper, onClick && classes.clickable)}
    >
      {background}
      {Icon !== undefined && Icon !== false ? (
        <EntityIcon
          icon={Icon}
          x={PADDING}
          y={(totalHeight - iconSize) / 2}
          width={iconSize}
          height={iconSize}
          className={classNames(
            classes.text,
            focused && 'focused',
            color === 'primary' && 'primary',
            color === 'secondary' && 'secondary',
          )}
        />
      ) : null}
      {!isRoot && onClose ? (
        <g
          className={classes.closeBtnGroup}
          transform={`translate(${PADDING + iconSize / 2}, ${CLOSE_BTN_OFFSET})`}
          onClick={e => {
            e.stopPropagation();
            onClose(id);
          }}
          style={{ cursor: 'pointer' }}
        >
          <circle
            r={CLOSE_BTN_R}
            className={classNames(
              classes.closeBtn,
              color === 'primary' && 'primary',
              color === 'secondary' && 'secondary',
            )}
          />
          <line
            x1={-5} y1={-5} x2={5} y2={5}
            style={{ stroke: 'white', strokeWidth: 2.2, strokeLinecap: 'round' }}
          />
          <line
            x1={5} y1={-5} x2={-5} y2={5}
            style={{ stroke: 'white', strokeWidth: 2.2, strokeLinecap: 'round' }}
          />
        </g>
      ) : null}
      <text
        ref={textRef}
        className={classNames(
          classes.text,
          focused && 'focused',
          color === 'primary' && 'primary',
          color === 'secondary' && 'secondary',
        )}
        x={textCenterX}
        y={totalHeight / 2}
        textAnchor="middle"
        alignmentBaseline="middle"
        style={{ visibility: dimensions.width === 0 ? 'hidden' : 'visible' }}
      >
        {allLines.map((line, i) => (
          <tspan
            key={`${line}-${i}`}
            className={classNames(i === 0 && classes.titleLine)}
            x={textCenterX}
            dy={
              i === 0
                ? -(allLines.length - 1) * (LINE_HEIGHT / 2) -
                  (hasMetaLines ? SPACER_EXTRA / 2 : 0)
                : i === 1 && hasMetaLines
                  ? LINE_HEIGHT + SPACER_EXTRA
                  : LINE_HEIGHT
            }
          >
            {line}
          </tspan>
        ))}
      </text>
      <title>{entityRef}</title>
    </g>
  );
}
