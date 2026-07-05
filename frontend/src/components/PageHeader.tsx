interface Props {
  eyebrow: string;
  title: string;
  description?: string;
}

export default function PageHeader({ eyebrow, title, description }: Props) {
  return (
    <div className="mb-8">
      <p className="label-eyebrow mb-2">{eyebrow}</p>
      <h1 className="font-display text-3xl md:text-4xl font-semibold text-atlas-text">{title}</h1>
      {description && <p className="text-atlas-subtext mt-2 max-w-2xl">{description}</p>}
    </div>
  );
}
