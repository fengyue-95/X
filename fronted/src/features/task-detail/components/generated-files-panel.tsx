import { SectionCard } from "../../../shared/ui/section-card";

export interface GeneratedFileViewModel {
  id: string;
  name: string;
  fileType: string;
  storageRef: string;
}

interface GeneratedFilesPanelProps {
  files?: GeneratedFileViewModel[];
}

const defaultFiles: GeneratedFileViewModel[] = [
  {
    id: "file-1",
    name: "openai-api-summary.md",
    fileType: "Markdown",
    storageRef: "/artifacts/openai-api-summary.md",
  },
  {
    id: "file-2",
    name: "browser-snapshot.png",
    fileType: "Image",
    storageRef: "/artifacts/browser-snapshot.png",
  },
];

/** 生成文件面板只展示已经产出的文件索引，避免把下载和渲染逻辑耦合进会话页。 */
export function GeneratedFilesPanel({ files = defaultFiles }: GeneratedFilesPanelProps) {
  return (
    <SectionCard
      title="生成文件"
      description="任务执行过程中产出的报告、截图和结构化文件都会在这里集中呈现。"
      accent="Files"
    >
      <div className="generated-file-list">
        {files.map((file) => (
          <article className="generated-file-card" key={file.id}>
            <strong>{file.name}</strong>
            <span>{file.fileType}</span>
            <p>{file.storageRef}</p>
          </article>
        ))}
      </div>
    </SectionCard>
  );
}
