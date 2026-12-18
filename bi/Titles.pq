let
  Source = Csv.Document(File.Contents(ResultsFolder & "/titles.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source),
  Typed = Table.TransformColumnTypes(Headers,{{"added_on",type date},{"added_year",Int64.Type},{"minutes",Int64.Type},{"seasons",Int64.Type},{"year_gap",Int64.Type}},"en-US")
in Typed
