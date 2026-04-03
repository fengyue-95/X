import { CSSProperties, useEffect, useState } from "react";

interface AuthStageSceneProps {
  isPasswordFocused: boolean;
}

interface CharacterSpec {
  id: string;
  label: string;
  variant: "purple" | "black" | "orange" | "yellow";
  x: number;
  bottom: number;
  width: number;
  height: number;
  gazeStrength: number;
  privacyLookX: number;
  privacyLookY: number;
  floatDuration: number;
  swayDuration: number;
}

const characterSpecs: CharacterSpec[] = [
  {
    id: "purple-rect",
    label: "紫色长方形角色",
    variant: "purple",
    x: 48,
    bottom: 18,
    width: 21,
    height: 54,
    gazeStrength: 1.15,
    privacyLookX: -3,
    privacyLookY: -2,
    floatDuration: 4.8,
    swayDuration: 6.2,
  },
  {
    id: "black-rect",
    label: "黑色长方形角色",
    variant: "black",
    x: 60,
    bottom: 18,
    width: 16,
    height: 44,
    gazeStrength: 0.95,
    privacyLookX: -2,
    privacyLookY: -1,
    floatDuration: 4.2,
    swayDuration: 5.4,
  },
  {
    id: "orange-arc",
    label: "橙色半圆角色",
    variant: "orange",
    x: 35,
    bottom: 18,
    width: 28,
    height: 22,
    gazeStrength: 1.25,
    privacyLookX: -4,
    privacyLookY: -1,
    floatDuration: 5.1,
    swayDuration: 6.6,
  },
  {
    id: "yellow-rounded",
    label: "黄色圆角矩形角色",
    variant: "yellow",
    x: 73,
    bottom: 18,
    width: 24,
    height: 32,
    gazeStrength: 1.1,
    privacyLookX: -3,
    privacyLookY: 0,
    floatDuration: 4.6,
    swayDuration: 5.9,
  },
];

/** 根据鼠标位置生成瞳孔偏移量，让每个角色看起来在盯着用户。 */
function buildGazeStyle(
  pointer: { x: number; y: number },
  character: CharacterSpec,
  isPasswordFocused: boolean,
): CSSProperties {
  const baseOffsetX = (pointer.x - character.x / 100) * 22 * character.gazeStrength;
  const targetCenterY = 0.56 - character.height / 220;
  const baseOffsetY = (pointer.y - targetCenterY) * 14 * character.gazeStrength;

  return {
    "--character-x": `${character.x}%`,
    "--character-bottom": `${character.bottom}%`,
    "--character-width": `${character.width}%`,
    "--character-height": `${character.height}%`,
    "--float-duration": `${character.floatDuration}s`,
    "--sway-duration": `${character.swayDuration}s`,
    "--privacy-look-x": `${character.privacyLookX}px`,
    "--privacy-look-y": `${character.privacyLookY}px`,
    "--pupil-offset-x": isPasswordFocused
      ? `${character.privacyLookX}px`
      : `${Math.max(-7, Math.min(7, baseOffsetX))}px`,
    "--pupil-offset-y": isPasswordFocused
      ? `${character.privacyLookY}px`
      : `${Math.max(-5, Math.min(5, baseOffsetY))}px`,
  } as CSSProperties;
}

/** 左侧角色舞台专门负责卡通几何角色的鼠标视线和隐私动画，不和认证表单耦合。 */
export function AuthStageScene({ isPasswordFocused }: AuthStageSceneProps) {
  const [pointer, setPointer] = useState({ x: 0.5, y: 0.5 });

  useEffect(() => {
    function handleWindowPointerMove(event: MouseEvent) {
      const viewportWidth = window.innerWidth || 1;
      const viewportHeight = window.innerHeight || 1;

      setPointer({
        x: Math.max(0, Math.min(1, event.clientX / viewportWidth)),
        y: Math.max(0, Math.min(1, event.clientY / viewportHeight)),
      });
    }

    window.addEventListener("mousemove", handleWindowPointerMove);

    return () => {
      window.removeEventListener("mousemove", handleWindowPointerMove);
    };
  }, []);

  return (
    <div
      className="auth-stage-scene"
      aria-label="几何角色舞台"
      data-scene-layout="single-row"
      data-privacy-mode={isPasswordFocused ? "true" : "false"}
      data-privacy-pose={isPasswordFocused ? "averted-eyes" : "direct-gaze"}
    >
      <div className="auth-stage-scene__glow auth-stage-scene__glow--top" />
      <div className="auth-stage-scene__glow auth-stage-scene__glow--bottom" />

      {characterSpecs.map((character) => (
        <div
          key={character.id}
          className={`auth-character auth-character--${character.variant}`}
          role="img"
          aria-label={character.label}
          style={buildGazeStyle(pointer, character, isPasswordFocused)}
        >
          <div className="auth-character__body">
            <div className="auth-character__eyes">
              <span className="auth-character__eye">
                <span className="auth-character__pupil" />
              </span>
              <span className="auth-character__eye">
                <span className="auth-character__pupil" />
              </span>
            </div>
            <div className="auth-character__mouth" />
          </div>
          <div className="auth-character__shadow" />
        </div>
      ))}
    </div>
  );
}
