import { SectionCard } from "../../../shared/ui/section-card";

export interface SearchResultCard {
  title: string;
  domain: string;
  summary: string;
  sourceType: string;
}

interface SearchResultsPanelProps {
  queries?: string[];
  results?: SearchResultCard[];
}

const defaultResults: SearchResultCard[] = [
  {
    title: "OpenAI API Docs",
    domain: "platform.openai.com",
    summary: "官方文档摘要与认证说明。",
    sourceType: "docs",
  },
];

/** 搜索结果面板负责把 query 标签和结果卡片显性展示出来。 */
export function SearchResultsPanel({
  queries = ["官网", "API 文档"],
  results = defaultResults,
}: SearchResultsPanelProps) {
  return (
    <SectionCard
      title="搜索结果"
      description="每次搜索都会保留 query 标签和来源卡片，方便回看采纳依据。"
      accent="Search"
    >
      <div className="query-tag-row">
        {queries.map((query) => (
          <span className="query-tag" key={query}>
            {query}
          </span>
        ))}
      </div>

      <div className="search-card-list">
        {results.map((result) => (
          <article className="search-card" key={`${result.domain}-${result.title}`}>
            <strong>{result.title}</strong>
            <span>{result.domain}</span>
            <p>{result.summary}</p>
            <em>{result.sourceType}</em>
          </article>
        ))}
      </div>
    </SectionCard>
  );
}
