import PptxGenJS from 'pptxgenjs';
import type { DeckSlide, DeckSlideState, ThemeId } from '../types';
import { getTheme } from './slideThemes';

export async function buildPptx(
  topic: string,
  slides: DeckSlide[],
  slideStates: Record<string, DeckSlideState>,
  selectedTheme: ThemeId,
) {
  const theme = getTheme(selectedTheme);
  const pptx = new PptxGenJS();
  pptx.layout = 'LAYOUT_WIDE';
  pptx.author = 'AI Workbench';
  pptx.subject = topic;
  pptx.title = topic;
  pptx.company = 'AI Workbench';

  slides.forEach((slide, index) => {
    const state = slideStates[slide.id];
    const pptSlide = pptx.addSlide();
    const isTitle = slide.slide_type === 'title';
    const isSection = slide.slide_type === 'section';
    const background = isTitle || isSection ? theme.headerBg : theme.background;

    pptSlide.background = { color: background };
    pptSlide.addText(isTitle ? topic : slide.title, {
      x: 0.6,
      y: 0.45,
      w: 12.1,
      h: 0.7,
      fontFace: 'Aptos Display',
      fontSize: isTitle ? 28 : 22,
      bold: true,
      color: theme.headerText,
      margin: 0,
    });

    if (isTitle) {
      pptSlide.addText(state?.bullets[0] ?? slide.description, {
        x: 0.65,
        y: 1.55,
        w: 11.5,
        h: 1,
        fontSize: 18,
        color: theme.headerText,
        breakLine: false,
        margin: 0,
      });
    } else {
      const bullets = state?.bullets ?? [];
      if (bullets.length > 0) {
        pptSlide.addText(
          bullets.map((bullet) => ({ text: bullet, options: { bullet: { indent: 18 } } })),
          {
            x: 0.8,
            y: 1.4,
            w: 11.6,
            h: 4.8,
            fontSize: 18,
            color: theme.bodyText,
            breakLine: true,
            paraSpaceAfter: 12,
            margin: 0,
          },
        );
      }
    }

    pptSlide.addText(`${index + 1}`, {
      x: 12.25,
      y: 6.75,
      w: 0.5,
      h: 0.25,
      align: 'right',
      fontSize: 9,
      color: isTitle || isSection ? theme.headerText : theme.slideNumberColor,
      margin: 0,
    });
  });

  await pptx.writeFile({ fileName: `${topic.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') || 'ai-workbench-deck'}.pptx` });
}